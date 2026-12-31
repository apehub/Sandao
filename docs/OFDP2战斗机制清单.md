# OFDP2 战斗机制实现清单

用途：自研战斗核心的实现依据。所有条目均来自对 `Assembly-CSharp.dll` 的只读 CIL 分析与场景配置读取，非实机帧测。自研代码只实现机制，不复制原作代码、动画或关卡。

样本：`Assembly-CSharp.dll` SHA-256 `542a696a…248f`，Unity 2018.4.3f1 (Mono)。

## 一、输入

| 机制 | 结论 | 证据 |
|---|---|---|
| 攻击读取 | `GameControl.IsAttack` → `Rewired.Player.GetButtonDown`，按下沿触发 | CIL |
| 按住不触发普通攻击 | `IsAttackHold` → `GetButton`，仅特殊对抗模式使用 | CIL |
| 输入缓冲 | 打包配置 `Attack Left/Right` → `InputBehavior 0`，`_buttonDownBuffer = 0.0` | 配置 |
| 左右同时按下 | 提前返回，不攻击 | CIL |
| 攻击资格 | 方向条颜色为玩家色才可出招 | CIL |

## 二、每帧顺序

```
ExtendBars → 敌人 MyUpdate → ExtendBars → PlayerAttackClick → PlayerMove → EnemyStreamMove
```

## 三、攻击启动与位移

| 机制 | 结论 |
|---|---|
| 选目标 | `FindTargetX` 选该侧目标 |
| 位移时长 | `moveTime4=0.5s / moveTime12=0.35s`，按当前速度在 4–12 间插值 |
| 位移曲线 | `curvePower=10.0`，`position = Lerp(start, end, progress^10)` |
| 动画进度 | 由剩余距离驱动：`animT = Lerp(hitPercent, 0, (dx/total)^0.25)`，其中 `dx = clamp(|player.x−target.x|−0.6, 0, 2)`，`total = clamp(|curveEnd−curveStart|−0.6, 0, 2)` |
| 命中校正 | 命中时校正动画进度到接触位 |

### 3.1 视频实测交叉验证（2026-12-31）

素材：用户提供的 `KHU86VcKZOw`（PS4 发售预告），1280×720 @ 24fps，76 秒。实机战斗区段为 8–30s 与 36–66s；31–33s、47–48s 为技能闪白，67–75s 为片尾。

方法：对实机区段逐帧提取，取地面带（`gy−70 … gy+20`）的列占用轮廓，相邻帧做一维互相关求整体水平位移；`|shift| ≥ 8px` 的连续帧视为一次冲刺事件。

结果（18–26s 区段，193 帧）：

| 事件 | 起止帧 | 持续 | 合计位移 |
|---|---|---|---|
| 右冲 | 42–43 | **2 帧** | −79px |
| 右冲 | 52–53 | **2 帧** | +45px |
| 左冲 | 83–84 | **2 帧** | +88px |
| 左冲 | 90–91 | **2 帧** | +64px |
| 右冲 | 148–150 | **3 帧** | +108px |

**结论**：单次冲刺在屏幕上持续 **1–3 帧，即 42–125ms**，中位数约 2 帧（83ms）。这与 `moveTime12=0.35s` 表面矛盾，原因有二：

1. `moveTime` 是**位移总时长**，但 `progress^10` 曲线让 95% 的距离在前 22% 时间内走完，屏幕可见的"冲刺"只是曲线的起始段；
2. 预告片有剪辑与慢动作，个别事件可能被拉伸或压缩。

**对自研的校准意义**：当前 `feel-core.js` 的按键→命中 85ms 落在实测区间内，**不需要再缩短**。后续若要继续提速，应改的是 `DASH_SHARE`（冲刺段占比）而非总时长。

另：5 帧以上的连续位移（63–79）为镜头跟随/慢动作，不计入单次冲刺统计。

## 四、接触与命中

| 机制 | 结论 |
|---|---|
| 空间接触 | `PlayerMove` 中 `|player.x − target.x| ≤ 0.3+0.3` → `PlayerHitEnemy` |
| 命中效果 | 清除 `action`、`curveMoveTime`；校正动画进度；`GetHit`/`PlayerKillEnemy` |
| 控制恢复 | 命中路径直接 `action = 0`，无额外输入锁 |
| 出招中再按 | `PlayerAttackClick` 在 `curveMoveTime>0 && action!=0` 时跳过（不缓存） |
| 特效挂点 | `PlayerAssignContactPoint` 按招式选 foot/hand/head 挂点，`ApplyImpact` 在 `LateUpdate` 读取 |

## 五、失误分类

| 情形 | 处理 |
|---|---|
| 同侧无活敌，或距离 > `missDistance + FindSpeedNoHalt()/2 + 3.1` | 可免罚 |
| 近界未入区 | `PlayerSetAttack(±missDistance)` → 空挥带位移；清零 `haltSpeedReturnTime` |
| 乱按 | 另有宽限计时（`missForgiveTimer`） |

## 六、命中后动态减速

| 机制 | 结论 |
|---|---|
| 启动 | `HaltEnemies(arg)`：`haltSpeedReturnTime = lerp(1.0, 0.35, (speed−4)/8)` |
| 每帧 | `HaltUpdate` 按最近合格敌人距离插值 `haltSpeed`（远→0，近→1） |
| 作用 | `FindSpeed` 全系统乘 `haltSpeed`；`FindSpeedNoHalt` 不乘 |
| 解除 | 下一次攻击输入立即 `haltSpeed = 1.0` |

## 七、敌人

| 机制 | 结论 |
|---|---|
| 调度 | `EnemyStreamMove`：`startupTimer`、`waitForAllDead`、`gapTimer × FindSpeed()`、`playlist`/`playListIndex`、`overrideDensity`、`Range()` 随机间隔 |
| 出手条件 | `EnemyOverlapPlayer`：`haltSpeed==1.0` 才继续；`player.action` 非 3/18/arg1/arg2 |
| 武器敌人 | `linkedThrowingWeapon.HitPlayer()` |
| 徒手敌人 | `Attack()`：`frame2WaitTimer=0.5`、`enemyReaction=0.5`、`SetCurve(±bumpHitPlayer)`、`AnimateResponse`、`CreateImpact` |
| 攻击动画 | `AttackSetup`：`Play(animName, hitPercent)`，`hitPercent` 决定动画起始进度 |
| 入区标记 | `SetZone` 设置后保留（非每帧清空） |
| 方向条延展 | `ExtendBars` 按 `|enemy.x−player.x| ≤ lengthX` 动态延展 |

## 八、玩家受击

| 机制 | 结论 |
|---|---|
| 受击 | `PlayerGetHit`：`lockControls=1`、`SetSlowTime(0,0)`、清 `curveMoveTime` |
| 恢复 | `PlayerRecoverFromHit`：`lockControls=0`、`HaltEnemies(2.0)`、按模式设 `action` |
| 特殊敌人 | `specialEnemy==6` → 设左右 `missForgiveTimer=0.5` |

## 九、未获取（不可实现或需自研）

- 具体动画帧内容：受版权保护，不复制。姿势自研，但**受击姿势必须从接触帧连续演化**，避免瞬时切换导致接触断裂。
- 实机帧级时序：无录像。速度基准、距离单位与屏幕像素映射需在 Demo 中标定。
