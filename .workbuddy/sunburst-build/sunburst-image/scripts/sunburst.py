"""One explicit request per invocation. Python 3.10+, standard library only."""
import argparse
import base64
import binascii
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import ssl
import struct
import sys
import time
import zlib

MODEL = 'gpt-image-2.6-sunburst'
HOST = 'aicode-api.gz4399.com'
BASE = 'https://' + HOST + '/api'
ROUTES = {'generate': '/api/v1/images/generations', 'edit': '/api/v1/images/edits',
          'continue': '/api/v1/responses'}
MiB = 1024 * 1024
PNG = b'\x89PNG\r\n\x1a\n'
TEST = {
    'prompt': '方形构图，一张原创黑白武侠小品，纯白纸面。中央一只圆滚滚、眉头紧锁的小麻雀，头顶三撮毛迎风炸开，单脚稳稳站在一顶斜悬的竹编斗笠尖上，另一只脚缩起，一副绝世高手的严肃神情。斗笠下两根细系带向左飞扬；右上仅两片风中的竹叶。斗笠大斜面与小鸟剪影形成强烈的大小反差。黑墨大块面，笔尖锋利，几根干脆的飞白线，留白充足，形体和轮廓完整。只画一只鸟、一顶斗笠，不画人物、地面、背景、文字、印章或水印。',
    'name': '斗笠上的小侠', 'out': 'sunburst-delivery', 'quality': 'low',
    'size': '1024x1024', 'n': 1, 'mode': 'generate'
}


class Stop(Exception):
    pass


def require(condition, code):
    if not condition:
        raise Stop(code)


def credential():
    file = Path.home() / '.workbuddy' / 'models.json'
    try:
        data = json.loads(file.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        raise Stop('config_unreadable') from None
    if isinstance(data, dict):
        data = data.get('models')
    require(isinstance(data, list), 'config_schema')
    rows = [r for r in data if isinstance(r, dict) and r.get('id') == MODEL]
    require(len(rows) == 1, 'need_one_exact_profile')
    url = rows[0].get('url')
    require(isinstance(url, str) and url.rstrip('/') in (BASE, BASE + '/v1'), 'wrong_gateway')
    key = rows[0].get('apiKey')
    require(isinstance(key, str) and re.fullmatch(r'[!-~]{8,1024}', key), 'credential_missing_or_invalid')
    return key


def tls_context():
    ctx = ssl.create_default_context()
    extra = os.environ.get('NODE_EXTRA_CA_CERTS')
    if extra and Path(extra).is_file():
        try:
            ctx.load_verify_locations(cafile=extra)
        except (OSError, ssl.SSLError):
            raise Stop('invalid_local_ca') from None
    return ctx


def local_path(root, value):
    require(isinstance(value, str) and value.strip() and not value.startswith(('\\\\', '//')), 'invalid_path')
    p = Path(value)
    require('..' not in p.parts and ':' not in value[len(p.drive):], 'invalid_path')
    path = (root / p).resolve()
    require(path.is_relative_to(root), 'outside_project')
    require(not any(part.startswith('.') for part in path.relative_to(root).parts), 'private_path')
    return path


def reference(path):
    suffix = path.suffix.lower()
    require(suffix in ('.png', '.jpg', '.jpeg', '.webp') and path.is_file(), 'reference_not_image')
    require(0 < path.stat().st_size <= 20 * MiB, 'reference_size')
    with path.open('rb') as f:
        buf = f.read(20 * MiB + 1)
    require(len(buf) <= 20 * MiB, 'reference_size')
    if suffix == '.png' and buf.startswith(PNG):
        return 'png', buf
    if suffix in ('.jpeg', '.jpg') and buf.startswith(b'\xff\xd8\xff'):
        return 'jpeg', buf
    if suffix == '.webp' and buf[:4] == b'RIFF' and buf[8:12] == b'WEBP':
        return 'webp', buf
    raise Stop('reference_bad_signature')


def normalize(job, root):
    require(isinstance(job, dict), 'job_must_be_object')
    allowed = {'prompt', 'mode', 'images', 'n', 'quality', 'size', 'out', 'name'}
    require(not set(job).difference(allowed), 'unknown_option')
    prompt = job.get('prompt')
    require(isinstance(prompt, str) and 1 <= len(prompt.strip()) <= 32000, 'bad_prompt')
    require(not re.search(r'(?i)(?:\b(?:sk-|cr_)[A-Za-z0-9_-]{18,}|authorization\s*:\s*bearer\s+\S+)', prompt), 'possible_secret')
    paths = job.get('images', [])
    require(isinstance(paths, list) and len(paths) <= 8, 'bad_reference_list')
    mode = job.get('mode', 'edit' if paths else 'generate')
    require(isinstance(mode, str) and mode in ROUTES, 'bad_mode')
    require(bool(paths) == (mode != 'generate'), 'reference_mode_mismatch')
    n = job.get('n', 1)
    require(type(n) is int and 1 <= n <= 10 and (mode != 'continue' or n == 1), 'bad_count')
    quality = job.get('quality', 'auto')
    require(quality in ('auto', 'low', 'medium', 'high'), 'bad_quality')
    size = job.get('size', 'auto' if paths else '1024x1024')
    require(size in ('auto', '1024x1024', '1024x1536', '1536x1024'), 'bad_size')
    name = job.get('name', 'image')
    require(isinstance(name, str) and re.fullmatch(r'[\w-]{1,52}', name), 'bad_name')
    out = local_path(root, job.get('out', 'art/sunburst' if (root / 'art').is_dir() else 'generated-images/sunburst'))
    require(not out.exists() or out.is_dir(), 'bad_output_directory')
    refs = []
    for p in paths:
        refs.append(reference(local_path(root, p)))
        require(sum(len(b) for _, b in refs) <= 40 * MiB, 'references_too_large')
    return dict(prompt=prompt.strip(), mode=mode, size=size, quality=quality, n=n, refs=refs, name=name, out=out)


def multipart(fields, refs):
    boundary = 'wb' + secrets.token_hex(18)
    start = ('--' + boundary + '\r\nContent-Disposition: form-data; name=').encode('ascii')
    parts = []
    for name, value in fields.items():
        parts += [start, f'"{name}"\r\n\r\n{value}\r\n'.encode('utf-8')]
    key = 'image' if len(refs) == 1 else 'image[]'
    for i, (kind, buf) in enumerate(refs):
        header = f'"{key}"; filename="ref{i+1}.{kind}"\r\nContent-Type: image/{kind}\r\n\r\n'
        parts += [start, header.encode('ascii'), buf, b'\r\n']
    parts.append(('--' + boundary + '--\r\n').encode('ascii'))
    return 'multipart/form-data; boundary=' + boundary, b''.join(parts)


def build(job):
    options = {'model': MODEL, 'output_format': 'png'}
    for k in ('size', 'quality'):
        if job[k] != 'auto':
            options[k] = job[k]
    if job['mode'] == 'continue':
        # Stateless continuation: the previous output is image 1. No server-side history needed.
        parts = [{'type': 'input_text', 'text': job['prompt']}]
        for kind, buf in job['refs']:
            parts.append({'type': 'input_image', 'image_url': f'data:image/{kind};base64,' + base64.b64encode(buf).decode('ascii')})
        body = {'model': MODEL, 'store': False, 'stream': False,
                'input': [{'role': 'user', 'content': parts}],
                'tools': [{'type': 'image_generation', 'action': 'edit', **options}]}
    else:
        body = dict(options, prompt=job['prompt'], n=job['n'])
        if job['mode'] == 'edit':
            return multipart(body, job['refs'])
    return 'application/json', json.dumps(body, ensure_ascii=False).encode('utf-8')


def model_tag(value):
    if not isinstance(value, str) or not value:
        return None
    return value if re.fullmatch(r'gpt-[a-zA-Z0-9.-]{1,65}', value) else 'other'


def error_code(payload):
    err = payload.get('error', payload) if isinstance(payload, dict) else {}
    if not isinstance(err, dict):
        err = {'message': err}
    code = err.get('code') or err.get('type')
    if code in ('model_not_allowed', 'model_not_found', 'invalid_model', 'invalid_api_key', 'invalid_value',
                'insufficient_quota', 'unsupported_parameter', 'invalid_request_error', 'rate_limit_exceeded',
                'invalid_size', 'content_policy_violation', 'permission_denied', 'unsupported_model'):
        known = code
    else:
        known = 'gateway_error'
    msg = str(err.get('message', '')).lower()
    if 'chat completions' in msg:
        return 'chat_endpoint_rejected'
    if 'model' in msg and any(x in msg for x in ('not supported', 'not found', 'unknown model', 'does not exist', 'unsupported model', 'invalid model', '不支持')):
        return 'model_rejected'
    return known


def post(job, content_type, body, key, ctx, report):
    # The destination and paths are fixed. Never follow redirects or replay a POST.
    conn = http.client.HTTPSConnection(HOST, timeout=25, context=ctx)
    try:
        conn.connect()
        conn.sock.settimeout(240 * job['n'] + 60)
        report['submitted'] = True
        conn.request('POST', ROUTES[job['mode']], body=body, headers={
            'Authorization': 'Bearer ' + key, 'Content-Type': content_type,
            'Accept': 'application/json', 'Accept-Encoding': 'identity', 'Connection': 'close'})
        res = conn.getresponse()
        report['http'] = res.status
        req_id = res.getheader('x-request-id') or res.getheader('x-trace-id')
        if req_id and re.fullmatch(r'(?:req[_-])?[a-fA-F0-9-]{12,80}', req_id) and key not in req_id:
            report['request_id'] = req_id
        for k in ('openai-model', 'x-model', 'x-image-model', 'x-upstream-model'):
            tag = model_tag(res.getheader(k))
            if tag and key not in tag:
                report.setdefault('model_fields', {})['header.' + k] = tag
        limit = min(160, 36 * job['n']) * MiB if res.status == 200 else 128 * 1024
        raw = res.read(limit + 1)
        require(len(raw) <= limit, 'response_too_large')
        require(not 300 <= res.status < 400, 'redirect_refused')
        try:
            data = json.loads(raw)
        except (ValueError, UnicodeError):
            raise Stop('non_json_response') from None
        require(isinstance(data, dict), 'invalid_response')
        if res.status != 200 or data.get('error'):
            raise Stop(error_code(data))
        return data
    finally:
        conn.close()


def check_png(blob):
    # Verify chunk boundaries, all CRCs and bounded decompression for non-interlaced PNG.
    require(blob.startswith(PNG), 'not_png')
    pos = len(PNG)
    pieces = []
    header = None
    while pos + 12 <= len(blob):
        size, kind = struct.unpack_from('>I4s', blob, pos)
        end = pos + 8 + size
        require(end + 4 <= len(blob), 'truncated_png')
        require(zlib.crc32(blob[pos+4:end]) == struct.unpack_from('>I', blob, end)[0], 'png_crc')
        chunk = blob[pos+8:end]
        pos = end + 4
        if header is None:
            require(kind == b'IHDR' and size == 13, 'bad_png_header')
            header = struct.unpack('>IIBBBBB', chunk)
        elif kind == b'IDAT':
            pieces.append(chunk)
        elif kind == b'IEND':
            require(size == 0 and pos == len(blob) and pieces, 'bad_png_end')
            break
    else:
        raise Stop('incomplete_png')
    w, h, depth, color, comp, filt, interlace = header
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color)
    require(channels and 0 < w <= 8192 and 0 < h <= 8192 and w*h <= 20000000 and
            depth in (1, 2, 4, 8, 16) and comp == filt == 0 and interlace in (0, 1), 'unsupported_png')
    passes = [(0, 0, 1, 1)] if not interlace else [(0,0,8,8),(4,0,8,8),(0,4,4,8),(2,0,4,4),(0,2,2,4),(1,0,2,2),(0,1,1,2)]
    rows = []
    for x, y, dx, dy in passes:
        pw, ph = len(range(x, w, dx)), len(range(y, h, dy))
        if pw and ph:
            rows.extend([1 + (pw * channels * depth + 7) // 8] * ph)
    decoder = zlib.decompressobj()
    try:
        pixels = decoder.decompress(b''.join(pieces), sum(rows) + 1)
    except zlib.error:
        raise Stop('bad_png_data') from None
    require(decoder.eof and not decoder.unused_data and len(pixels) == sum(rows), 'bad_png_length')
    i = 0
    for stride in rows:
        require(pixels[i] <= 4, 'bad_png_filter')
        i += stride
    return f'{w}x{h}'


def decode(payload, report):
    via_responses = report['mode'] == 'continue'
    pool = payload.get('output' if via_responses else 'data')
    require(isinstance(pool, list), 'missing_image_list')
    items = [it for it in pool if isinstance(it, dict) and
             (not via_responses or it.get('type') == 'image_generation_call')]
    require(items and len(items) <= report['n'], 'unexpected_image_count')
    fields = report.setdefault('model_fields', {})
    rows = [('body', payload)]
    group = 'output' if via_responses else 'data'
    rows += [(f'{group}[{i}]', row) for i, row in enumerate(pool)
             if isinstance(row, dict) and (not via_responses or row.get('type') == 'image_generation_call')]
    for source, row in rows:
        for key in ('model', 'image_model', 'actual_model', 'upstream_model'):
            value = model_tag(row.get(key))
            if value:
                fields[source + '.' + key] = value
    # A Responses driver is not the image model. Never count request fields as evidence.
    drivers = {'body.model', 'body.upstream_model', 'header.openai-model', 'header.x-model', 'header.x-upstream-model'}
    image_tags = sorted({m for source, m in fields.items() if not via_responses or source not in drivers or m.startswith('gpt-image-')})
    report['reported_models'] = sorted(set(fields.values()))
    if any(m != MODEL for m in image_tags):
        report['model_status'] = 'mismatch'
    elif image_tags == [MODEL]:
        report['model_status'] = 'gateway_reports_requested_id'
    else:
        report['model_status'] = 'unconfirmed'
    key = 'result' if via_responses else 'b64_json'
    for it in items:
        val = it.get(key)
        require(isinstance(val, str) and val, 'missing_base64')
        if val.startswith('data:image/png;base64,'):
            val = val.split(',', 1)[1]
        try:
            img = base64.b64decode(val, validate=True)
        except (ValueError, binascii.Error):
            raise Stop('malformed_base64') from None
        yield img, check_png(img)


def execute(job, send, report):
    key = credential()
    ctx = tls_context()
    ctype, body = build(job)
    require(key.encode('ascii') not in body and key not in str(job['out']) and key not in job['name'], 'possible_secret')
    report.update(mode=job['mode'], n=job['n'], references=len(job['refs']), size=job['size'],
                  endpoint=ROUTES[job['mode']], quality=job['quality'])
    if not send:
        report['status'] = 'dry_run'
        return 0
    dest = job['out']
    dest.mkdir(parents=True, exist_ok=True)
    require(os.access(dest, os.W_OK), 'output_not_writable')
    payload = post(job, ctype, body, key, ctx, report)
    run_id = time.strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(3)
    for i, (blob, dims) in enumerate(decode(payload, report), 1):
        tag = report['model_status']
        label = {'mismatch': 'model-mismatch', 'unconfirmed': 'unverified', 'gateway_reports_requested_id': 'sunburst'}[tag]
        if tag == 'mismatch':
            dest = job['out'] / 'model-mismatch'
            require(not dest.is_symlink() and dest.resolve().parent == job['out'], 'unsafe_output_path')
            dest.mkdir(exist_ok=True)
        target = dest / f"{job['name']}-{label}-{run_id}-{i:02d}.png"
        with target.open('xb') as f:
            f.write(blob)
        report['files'].append({'path': str(target), 'size': dims, 'bytes': len(blob)})
    report['size_matches'] = None if job['size'] == 'auto' else all(f['size'] == job['size'] for f in report['files'])
    # Save only allowlisted fields next to results. Never save prompts, source paths, headers or raw response bodies.
    receipt = dest / f"{job['name']}-{run_id}-receipt.json"
    summary = {k: report[k] for k in ('requested_model', 'request_id', 'mode', 'http', 'n', 'size',
               'quality', 'size_matches', 'model_fields', 'model_status', 'reported_models') if k in report}
    summary['files'] = [dict(name=Path(f['path']).name, size=f['size'], bytes=f['bytes']) for f in report['files']]
    text = json.dumps(summary, ensure_ascii=False, indent=2)
    require(key not in text, 'possible_secret')
    with receipt.open('x', encoding='utf-8') as f:
        f.write(text + '\n')
    report['receipt'] = str(receipt)
    require(len(report['files']) == job['n'], 'partial_batch')
    require(report['model_status'] != 'mismatch', 'explicit_model_mismatch')
    report['status'] = 'image_received' if report['model_status'] == 'gateway_reports_requested_id' else 'image_received_version_unverified'
    return 0


def main():
    cli = argparse.ArgumentParser(description='Sunburst via company gateway. Offline unless --send is present.')
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument('--test', action='store_true', help='One low-quality 1024px original illustration, no references')
    group.add_argument('--job', metavar='FILE', help='Project-local UTF-8 job JSON, or - for stdin')
    cli.add_argument('--send', action='store_true', help='Submit exactly one billable request, no retries')
    args = cli.parse_args()
    report = dict(status='failed', requested_model=MODEL, submitted=False, files=[])
    start = time.monotonic()
    code = 1
    try:
        root = Path.cwd().resolve()
        if args.test:
            task = TEST
        elif args.job == '-':
            task = json.load(sys.stdin)
        else:
            path = local_path(root, args.job)
            require(path.suffix.lower() == '.json' and path.stat().st_size < MiB, 'invalid_job_file')
            task = json.loads(path.read_text(encoding='utf-8-sig'))
        code = execute(normalize(task, root), args.send, report)
    except Stop as e:
        report['error'] = str(e)
    except (TimeoutError, KeyboardInterrupt):
        report['error'] = 'interrupted_or_timed_out'
    except ssl.SSLCertVerificationError:
        report['error'] = 'certificate_verification_failed'
    except ssl.SSLError:
        report['error'] = 'tls_error'
    except (http.client.HTTPException, ConnectionError):
        report['error'] = 'transport_failed'
    except (OSError, ValueError, TypeError) as e:
        report['error'] = type(e).__name__
    except Exception:
        report['error'] = 'unexpected_failure'
    report['seconds'] = round(time.monotonic() - start, 2)
    print(json.dumps(report, ensure_ascii=False))
    return code


if __name__ == '__main__':
    sys.exit(main())
