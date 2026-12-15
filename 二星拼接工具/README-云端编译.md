# 二星拼接工具：云端生成 Windows 独立 EXE

本项目配置了 GitHub Actions。上传源码后，GitHub 会在 Windows 云端自动编译单文件 EXE；运行 EXE 的电脑无需安装 Python。

按 `云端编译说明.txt` 操作。关键是保留 `.github/workflows/build-windows-exe.yml` 路径，并在仓库的 **Actions** 页面运行 **Build Windows EXE** 工作流。完成后从运行记录底部的 **Artifacts** 下载 `二星拼接工具-Windows-x64`。

> 当前压缩包包含源码和自动构建配置，不包含已编译、已验证的 EXE。
