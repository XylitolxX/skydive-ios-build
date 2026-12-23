# Skydive 免费账号构建版

在 GitHub Actions 上用 Xcode 27 构建 [JuanQuenga/skydive-ios](https://github.com/JuanQuenga/skydive-ios)（固定提交）的未签名 IPA，并打补丁让免费 Apple 账号（个人团队）也能签名：

- 移除了内嵌的数据包隧道扩展和 Network Extension 权限，因为免费账号无法签名该能力。
- App 不再启动自己的隧道；请先连接外部 **LocalDevVPN** App，它提供相同的 `10.7.0.1` 回环路由。
- Bundle ID 为 `com.moabd58.skydive`。
- 本 Fork 增加了多语言界面：简体中文、繁體中文、日本語、한국어、Español、Français、Deutsch（及英文原版），可在设置里自主切换，重启 App 生效。

工作流会把未签名 IPA 发布为 Release 附件。在 Windows 上用免费 Apple ID 通过 Sideloadly 签名安装（签名有效期 7 天），或用全能签等工具重签；设备需为 iOS 27 并开启开发者模式。Skydive 本身是非官方项目，需要有 Skydive 访问权限的 ChatGPT 账号。
