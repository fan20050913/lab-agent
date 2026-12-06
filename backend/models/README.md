# 本地向量模型（不随仓库分发）

`kb_service` 用本地的中文 embedding 模型建 Chroma 知识库，模型文件约 180MB，
因此不进版本库，需要自行下载到本目录。

- 模型：`BAAI/bge-small-zh-v1.5`
- 目标路径：`backend/models/bge-small-zh-v1.5/`

下载方式（任选其一）：

```powershell
# HuggingFace CLI
huggingface-cli download BAAI/bge-small-zh-v1.5 --local-dir backend/models/bge-small-zh-v1.5

# 或 ModelScope 命令行 / 网页下载后解压到同一路径
```

目录内至少需要这些文件：

```
config.json
tokenizer.json
vocab.txt
model.safetensors   （或 pytorch_model.bin）
modules.json
1_Pooling/config.json
```

缺少模型时服务仍能启动，但首次调用知识库检索会报错；把模型放好后重启即可。
`backend/data/chroma/` 是构建出来的向量库，同样不入库，删掉会自动重建。
