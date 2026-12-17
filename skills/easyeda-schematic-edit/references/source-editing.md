# 源码批量改图要点

只有 `sch_Primitive*` API 难以可靠完成成片布局时才使用 `sys_FileManager.getDocumentSource()` / `setDocumentSource()`。方法签名、源码格式以已安装的 `easyeda-api/references/` 与 `easyeda-api/format/schematic/` 为准，先在当前版本核实。

## 解析与坐标

- 每行由 JSON 头、`||`、JSON 主体和通常存在的末尾 `|` 组成。`getDocumentSource()` 返回的**最后一行可能没有末尾 `|`**；解析时允许缺失，重新序列化时统一补齐。否则最后一个图元可能被静默丢弃。
- 原理图 API 坐标的正 Y 向上；源码中的 `y` 通常为其负值。先用已知器件和截图确认坐标变换，再批量移动。
- 移动器件时，组件坐标和它的可见属性坐标要一起平移；引脚实际位置要从 API 重新读取或依据当前元件几何关系计算，不能猜。

## 导线与标签

- 一条导线至少有 `WIRE` 父图元及 `LINE` 子图元；网络名存于父导线的 `NET` 属性。写回时先放父图元，再放相关子图元；新 ID 与 ticket 必须唯一。
- 导线端点必须准确接在引脚坐标。一个分支要接在另一导线上时，必要时将被接导线拆成共端点的线段。标签须附属于目标导线，避免仅在视觉上靠近。
- 对同区多端网络，可用母线连接后放一个标签；检查母线及引出线是否与异网导线相交。输出的图面应能读出主要功能路径，而非给每个引脚孤立贴标签。

## 写回后验证

`setDocumentSource()` 可能返回 `true` 却丢弃不合规的行。写回后重新读取源码，比较期望的 `COMPONENT`、`WIRE`、`LINE`、`ATTR` 数量和关键 ID；再通过 `sch_ManufactureData.getNetlistFile('v.enet')` 解析各 `components[uniqueId].pinInfoMap[pinNumber].net`，逐引脚比较。对承诺保留 PCB 网络的改图，要求网络名和对应引脚均一致；自动网络名变化不能未经检查就当作无影响。

完成后保存、关闭并重开页面，看实际画面是否与 API 中的坐标一致。PCB 同步预览可能仅报告器件值或供应商属性变化；检查清单后取消预览即可保持 PCB 原状。
