# Pro 2.1 V12 六针版 · 审计交接

**截至 2026-12-26，项目自检完成，独立审计结论待填写。** 本次基线为 [c10e72303a637bce4a57bd73ee4d6628f53470eb](https://github.com/LeeeeeoShi/intelligent-badge/commit/c10e72303a637bce4a57bd73ee4d6628f53470eb)。以下检查覆盖 [V12 硬件目录](../../../hardware/pro-2.1-v12-6pin/)的 108 个文件。下载当前 `main` 可同时取得本页和复验报告，原硬件提交不含本次新增文档。

[当前进度](../../../PROGRESS.md) · [封装与接线说明](../../../hardware/pro-2.1-v12-6pin/README.md) · [装配剖面图](../../../hardware/pro-2.1-v12-6pin/assembly.svg) · [核验记录模板](review.csv)

## 先核对原始结果

| 设计 | 网表引脚 | ERC | DRC | 未连接 | 图板差异 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pro21_c50 | 571 | [0](Pro21_c50-erc.json) | [0](Pro21_c50-drc.json) | 0 | 0 |
| Link51 | 57 | [0](Link51-erc.json) | [0](Link51-drc.json) | 0 | 0 |

四份 KiCad 10.0.8 JSON 均包含 error、warning、exclusion，`ignored_checks` 为空。ERC 看各页 `violations`，DRC 看 `violations`、`unconnected_items` 和 `schematic_parity`。两个工程配置均未列出 ERC/DRC 排除项。请另审[主板自定义规则](../../../hardware/pro-2.1-v12-6pin/Pro21_c50/Pro21_c50.kicad_dru)和工程内的约束值是否满足实际板厂能力。

[校验脚本](../../../hardware/pro-2.1-v12-6pin/verify.py)还核对 J2、J5、板间八线、焊盘尺寸、网络与屏尾投影。[钢网脚本](../../../hardware/pro-2.1-v12-6pin/check_paste.py)只检查板内与库内的暂定开口是否一致。[复验输出摘录](verify.txt)中的 PASS 不代表厂商认可开口，也不代表实物净空足够。

## 如何复验

在仓库根目录执行以下命令。使用 `git archive` 隔离工作区改动。macOS 示例使用 KiCad 10 随附的 Python，其他系统使用能导入 `pcbnew` 的对应 Python 和同版 `kicad-cli`。

```sh
set -eu
rev=c10e72303a637bce4a57bd73ee4d6628f53470eb
dir=hardware/pro-2.1-v12-6pin
tmp=$(mktemp -d)
git archive --format=tar -o "$tmp/source.tar" "$rev" "$dir"
tar -xf "$tmp/source.tar" -C "$tmp"
cp docs/audit/v12/SHA256SUMS "$tmp/"
cd "$tmp"
shasum -a 256 -c SHA256SUMS
KICAD=/Applications/KiCad/KiCad.app/Contents
export KICAD_CLI="$KICAD/MacOS/kicad-cli"
"$KICAD_CLI" version
"$KICAD/Frameworks/Python.framework/Versions/Current/bin/python3" "$dir/verify.py"
```

预期 [SHA256SUMS](SHA256SUMS) 中 108 项全部为 OK，脚本退出码为 0。若使用 GitHub 下载的 ZIP，无 Git 历史时可在解压后的仓库根目录执行 `shasum -a 256 -c docs/audit/v12/SHA256SUMS`，通过后按[硬件说明](../../../hardware/pro-2.1-v12-6pin/README.md)运行脚本。若哈希不同，先确认所审版本，勿直接引用本页结论。

需要自行留存原始报告时，接续上面的命令运行。输出在临时目录中，报告时间会与本次记录不同。

```sh
for board in Pro21_c50 Link51; do
  src="$dir/$board/$board"
  "$KICAD_CLI" sch erc --severity-all --format json --exit-code-violations -o "$tmp/$board-erc.json" "$src.kicad_sch"
  "$KICAD_CLI" pcb drc --severity-all --refill-zones --schematic-parity --format json --exit-code-violations -o "$tmp/$board-drc.json" "$src.kicad_pcb"
done
printf '报告目录 %s\n' "$tmp"
```

## 待核问题与关闭条件

以下九项均未关闭。V01–V07 涉及制造、装配或供电，优先复核。先查图纸和现有资料，缺样件、厂商答复或安全条件时记录缺口。本页不授权制作样件、带电试错或下单。

| 编号 | 已知情况 | 关闭前需要的证据 |
| --- | --- | --- |
| V01 屏尾与钢网 | J5 为 FG-FPC0509-18RL-TAG。暂定 20 个 0.15 × 0.40 mm 居中开口。若原图内框代表开口，信号脚有 0.05 mm 偏移差，固定脚长度差 0.10 mm | 对照 HD21023C18 第 10 页与[富港图第 2 页](https://atta.szlcsc.com/upload/public/pdf/source/20260128/38B142C213F65E45FEC55AA61277C946.pdf#page=2)，取得同后缀分层图和屏尾批次数据。核对切边、圆角、指宽、总厚、接触方向和钢网叠图 |
| V02 焊尾干涉 | J2.4–6 落入 FPC 投影，1.50 mm 焊尾减 1.00 mm 板厚，焊前名义伸出 0.50 mm | 提供焊后最高点、排线最低点及公差，确认插入、扣锁、回折全过程有足够净空，附侧视照片 |
| V03 磁吸与结构 | 两份 0615240400 无耳图标磁极、未标脚号。母座 N 靠 1 脚为项目约定。两端局部超过弧形板边 | 在公母接合面照片上标极性和脚号，附断电逐脚导通表。核对错位、外壳承托、TF 退卡、屏背和天线周围空间 |
| V04 制造与布线 | 静态检查仅应用工程现有规则 | 取得板厂叠层、USB 差分阻抗与回流复核、成品孔公差和 CAM 意见，核对封装、裸露焊盘及钢网。保留对应工程版本 |
| V05 USB 与切源 | U4 为 BQ24073，JP1/JP2 连接 USB 数据通路。普通 USB 默认电流下存在充电待机或启动受限风险 | 复核跳线组合、U21 配置及 EEPROM 读回、枚举和挂起电流、无电池启动与双源切换。提交授权电流依据及实测波形 |
| V06 磁吸保护 | D7.5 在网表中为单节点 `unconnected-(D7-VCL-Pad5)`，D7.2 接 DOCK_RETURN_RAW。规则通过仍需确认钳位和回流 | 取得器件方对 VCL 浮接的书面意见，复核 Q7 回流、共地路径及正常负载压降。反接与错位仅做断电分析 |
| V07 电池与温控 | 缺配套电池 NTC 曲线、充电保护与温升实测 | 核对电芯和温度传感器规格、阈值及容差，提交合规台架禁充、恢复、温升记录 |
| V08 固件与整机 | 硬件目录不含 V12 固件交付。受控构建、烧录及整机验证需另行审计 | 固定主机和 Link51 代码版本与工具链。附镜像校验、烧录、八线通信、背光与屏幕时序、音频和无线并发记录 |
| V09 采购 | 两板 BOM 可查，20 台成本仍为估算 | 将器件后缀、封装、库存、阶梯价、损耗、运费和装配费用逐项对回当前 BOM，附带日期的报价 |

## 如何提交审计意见

复制 [review.csv](review.csv)，每项记录审计人、日期、提交号、板号或样件批次、位号、复现条件、预期与实际、证据链接及结论。缺证据填“待验证”，有可复现偏差填“不通过”，完成对应验证后再填“通过”。同一问题有多个样件时分行记录。修改设计后附修订提交号和回归结果，原始记录保留。

供应商原始 PDF、可选 ESP32 STEP、固件构建环境、实物照片与波形均未包含在这 108 个文件中。仅凭本仓库可复现上述静态检查，无法完成供应商、整机或量产签核。
