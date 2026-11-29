# 来源：ZIP 元数据与字节可复现性

[正文](../../GameLibrary/引擎与工具/构建发布/可复现构建/资源文件没变，为什么两次打包的哈希不同.md) · [复现试件](../实验/ZIP归档的字节一致性/README.md)

- PKWARE，[APPNOTE 6.3.10](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT)，§4.3.7 和 §4.3.12：本地头和中央目录字段；§4.4.6 说明 MS-DOS 日期时间以及中央目录加密时的本地头遮蔽，本试件不含加密；§4.4.15 外部属性按宿主系统解释。
- Python 3.12，[zipfile 文档](https://docs.python.org/3.12/library/zipfile.html)，ZipInfo、ZipFile.infolist、ZipFile.read：成员属性、顺序、以成员对象区分同名输入。不同解包器是否应用权限由 Linux/Info-ZIP 对照验证一例，不视为普遍承诺。
- Reproducible Builds，[Archive metadata](https://reproducible-builds.org/docs/archives/) 对时间、权限、顺序和附加字段的写入经验；[SOURCE_DATE_EPOCH](https://reproducible-builds.org/docs/source-date-epoch/) 统一的是时间输入，仍需实际工具的采用和格式转换。
- [读回结果](../实验/ZIP归档的字节一致性/result.json) 是真实生成的 ZIP 字节及解压成员统计，不是其他容器实现、Steam 差分下载、签名或加密试件。
