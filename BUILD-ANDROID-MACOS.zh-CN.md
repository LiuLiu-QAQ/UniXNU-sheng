# sheng 8GB+256GB 安卓/macOS 构建候选

分支 `android-macos-8gb-256gb-v1.1.0` 将原双系统提交 `70b5ecf` 与上游
`v1.1.0`（`f9d82c2`）合并。新版仍需在 macOS runner 构建并上机验证。

## 当前验证与计划

OS4.0.4.0.XNXCNXM 下临时启动 peiyuesheng TWRP 20261205-1231 成功。
ADB root、六个 UFS LUN 的主备 GPT/CRC/范围已核对。
unixnu 已作为 /dev/block/sda30（GPT 第 30 项）落盘并 verify PASS，共 30408704 个
4096 字节扇区，精确容量 124554051584 字节（116.000000 GiB）。

| 区域 | First LBA | Last LBA | 字节数 |
|---|---:|---:|---:|
| 安卓 userdata | 3094592 | 33598207 | 124942811136 |
| macOS unixnu | 33598208 | 64006911 | 124554051584 |

逻辑扇区 4096 字节。macOS Data 为 96GiB。以上 unixnu 参数为真实落盘值。
安卓设置页的“128GB + EUA 8GB”还需单独的容量报告适配及实机验收。

## 修改内容

- board.toml 容量指向已验证的 unixnu，配置节仍名为 userdata。
- 在 CI checkout 中将固定 ShengUfs d9cdb02 的 RootLayout.h 改为查找 unixnu。
  原 git pin 不变，修改后文件 SHA-256 记录在 sheng-dualboot-build.json。
- boot 限制为 201326592 字节（192MiB），使用 8GB RAM SKU。
- configs/companion-pins.toml 记录 UniXNU 45d3308c、NativeMetal 19d7e705、UEFI f8cd5789。
- 独立 Data seed 缓存前缀避免复用原 210GiB 种子。
- Python 3.14 直接流式压缩 OS/SystemOS/App 与配套 vroot 表，不生成 17GiB
  原始中间文件。检查 RSA3072 签名、窗口哈希、每块哈希、内核 owner anchor，
  并确保根镜像、96GiB Data、1GiB 日志区及 4MiB 防护空间能同时放入分区。

## 从已有安装升级

1. 在本地合并目录运行 `git push -u origin android-macos-8gb-256gb-v1.1.0`。
2. 用 `Get-FileHash .\data.dbr -Algorithm SHA256` 核对原安装种子与同批
   `inputs.json` 的 `inputs.data_ramdisk.sha256`。把哈希设为 CI 保密变量
   `DATA_SEED_SHA256`。若缓存缺失，另将原文件的临时私有 HTTPS 下载地址设为
   `DATA_SEED_URL`。缓存与指定哈希冲突时构建会停止。
3. 在 Codemagic 选择新分支和 `macos-dualboot` 工作流，保持 `INIT_DATA=false`。
   若使用 GitHub Actions，选择同一分支，保留原来的平台标识并运行以下命令。

    gh workflow run package.yml --repo LiuLiu-QAQ/UniXNU-sheng --ref android-macos-8gb-256gb-v1.1.0 -f os=macos -f page_size=16k -f ram=8gb -f init_data=false -f data_size_gib=96

仅在首次安装且需要创建种子时启用 `init_data`。升级时保留已有 unixnu 根分区和 Data。
下载后核对 package.manifest.json 中的 package:device、package:main 和 driver:NativeMetal，
再把新 boot-8gb.img 与对应 B 槽原厂 boot、定制 kShimC runtime 合包。

### 在本机 Windows 工作区合包

确认原厂 B 槽备份仍对应当前 HyperOS 版本。将新构建的 `boot-8gb.img` 放到
`sheng` 工作区根目录，在该目录运行 PowerShell。下列命令沿用上次的自编译菜单，
将镜像和 JSON 报告写到 staging。目标槽位只写入报告。

```powershell
python .\boot\packer\make_boot.py `
  --stock-boot .\boot-work\inputs\android\boot_b.original.img `
  --macos-boot .\boot-8gb.img `
  --runtime .\out\runtime.bin `
  --packer .\boot\prebuilt\windows\MultiBootKernelPatcher.exe `
  --work .\boot-work\staging\work-v1.1.0 `
  --out .\boot-work\staging\boot_b_macos-v1.1.0.img `
  --target-slot b --default android --timeout-ms 8000
```

## 下载与核验

使用 GitHub Actions 时，下载同一成功任务的三组 artifacts，保留期为 1 天。

- images-macos-16k-8gb：boot-8gb.img、payload.img、kernel.macho 和构建清单。
- root-macos-16k-8gb：userdata-root.img.zst、userdata-root.json、root-verification.json。
- installation-seed-macos-16k：原始 Data seed 和输入记录，后续升级需保留。

首次安装需要根镜像时，可在 Python 3.14 的电脑上解压并校验。

    python scripts/decompress-sheng-root.py --input userdata-root.img.zst --report userdata-root.json --output userdata-root.img

脚本拒绝覆盖已有输出。解压需约 17GiB 额外磁盘空间。
编译成功不代表实机启动成功。boot-8gb.img 必须不超过 192MiB，根窗口及验证表必须配套。
该分支采用独立 unixnu，不使用原单系统的 fastboot flash userdata 命令。
分区、安卓文件系统准备、macOS 初始化和常驻双启动另行实施；保留原厂启动链，
先以临时启动验证。A/B 槽不能直接等同于两套完整系统。
