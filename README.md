# Playbook 静态库

为 Playbook 桌面端和中继服务构建 SQLCipher 和 OpenSSL。源代码版本由 Cargo.lock 固定。使用与 Playbook 源码构建相同的 libsqlite3-sys 编译选项和 OpenSSL 加密实现。

GitHub Actions 在各目标的原生架构上构建。

| 系统 | Rust target | 构建环境 |
| --- | --- | --- |
| macOS ARM64 | `aarch64-apple-darwin` | 最低系统版本 14.0 |
| Windows ARM64、AMD64 | `aarch64-pc-windows-msvc`、`x86_64-pc-windows-msvc` | MSVC 默认的动态 CRT |
| Linux ARM64、AMD64 | `aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-gnu` | Debian 12（Bookworm），使用 glibc |

发布标签使用 `v<SQLCipher 版本>-openssl<OpenSSL 版本>-r<构建修订>`。每个目标生成独立的 tar.gz 和 SHA-256 文件。归档内包含库、头文件、版本清单与第三方许可证。Playbook 固定发布版本及归档 SHA-256。

本机可在对应平台运行 `python3 build.py <Rust target>`。先用 rustup 安装 1.100.0 的对应工具链。Windows 需要对应架构的 Visual Studio Developer Command Prompt 和可使用 IPC::Cmd 的 Perl。

在 Linux 上可用与发布流程相同的容器构建本机架构的归档，结果写入 `artifacts/`。

```sh
docker run --rm -v "$PWD:/build" -w /build rust:1.100.0-bookworm \
  sh -ec 'python3 build.py "$(rustc -vV | sed -n "s/^host: //p")"'
```
