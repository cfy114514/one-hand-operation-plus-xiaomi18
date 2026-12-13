# One Hand Operation + 小米 18 本地适配

本机从 S23 提取的 9.3.13.0 为输入。安装 OneHandOperationPlus-9.3.13.0-Xiaomi18.apk 后，在辅助功能 → 已下载的应用 → One Hand Operation + 授权，进入应用打开总开关。小米手机管家中打开自启动，省电策略选无限制，在最近任务下拉卡片加锁。强行停止会使系统取消无障碍授权。

第一次启动沿用 S23 两边的返回、最近任务、主屏幕配置。默认使用系统长按触感，打开自定义振动后才使用应用时长。无障碍服务只接收侧边触控并执行导航，不订阅屏幕事件。三星专属面板、DeX、多窗口、应用透传和其他系统独占动作不保证可用。此版本由本机开发密钥重新签名，不能与三星原签名包互相覆盖。

## 本机构建

把压缩包内容解到本工作区的 work/port，原始 OneHandOperationPlus-9.3.13.0-S23.apk 放在 outputs。Python 3、Android Studio JBR、SDK 37 和 smali 路径见 build.py。首次构建前在 work/port 对原包解码一次。source.zip 是解码后的原始 smali 缓存，重新解码时用全新的目录。

```powershell
java -jar D:\crb_340\Binaries\smali\apktool.jar d -r -o orig ../../outputs/OneHandOperationPlus-9.3.13.0-S23.apk
python -X utf8 build.py
```

生成 port.apk。build.py 负责基础适配、编译和本机调试签名，more.py 保留原版触控区域和动画，manifest.py 添加 Android 无障碍服务，Navigation.java 负责窗口和导航，Compat.java 负责初始配置和触感。

## 停用

先关应用主开关，再关闭它的无障碍服务。可以在应用信息里关闭自启动、恢复智能省电，在最近任务里解除后台锁定。若需移除额外的 Android 电池优化豁免，可执行 `adb shell dumpsys deviceidle whitelist -com.samsung.android.sidegesturepad`。卸载会清除该应用的本地设置。
