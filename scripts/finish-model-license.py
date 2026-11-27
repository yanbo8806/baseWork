from pathlib import Path
import urllib.request,json
root=Path(__file__).resolve().parents[1];folder=root/'extensions/appliance-resources/licenses';url='https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507/raw/main/LICENSE'
content=(folder/'qwen3-LICENSE').read_bytes() if (folder/'qwen3-LICENSE').exists() else urllib.request.urlopen(url,timeout=30).read();assert b'Apache License' in content;(folder/'qwen3-LICENSE').write_bytes(content)
(folder/'MODEL-NOTICE.txt').write_text('Local demonstration model: Qwen3-4B-Instruct-2507, Q4_K_M quantization.\nWeights provenance and SHA-256: models/model-manifest.json in the release.\nQwen3 project license: Apache-2.0, fetched from '+url+'\nOriginal model: https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507\nQuantized distribution: https://ollama.com/library/qwen3:4b-instruct-2507-q4_K_M\n','utf8')
print('Qwen project license and model provenance recorded.')
