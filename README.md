# Playbook 桌面静态库

为 Playbook 桌面端构建 SQLCipher 和 OpenSSL。源代码版本由 Cargo.lock 固定。使用与 Playbook 源码构建相同的 libsqlite3-sys 编译选项和 OpenSSL 加密实现。

GitHub Actions 为 macOS ARM64、Windows ARM64 和 Windows AMD64 构建。macOS 产物以 14.0 为最低系统版本，Windows 产物使用 MSVC 默认的动态 CRT，与 Playbook 的 Rust 构建一致。

发布标签使用 `v<SQLCipher 版本>-openssl<OpenSSL 版本>-r<构建修订>`。每个目标生成独立的 tar.gz 和 SHA-256 文件。归档内包含库、头文件、版本清单与第三方许可证。Playbook 固定发布版本及归档 SHA-256。

本机可在对应平台运行 `python3 build.py <Rust target>`。先用 rustup 安装 1.100.0 的对应工具链。Windows 需要对应架构的 Visual Studio Developer Command Prompt 和可使用 IPC::Cmd 的 Perl。
