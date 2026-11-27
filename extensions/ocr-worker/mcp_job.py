"""Call Xiaomi's own task pipeline. No duplicate prompts, cropper or OCR postprocessor."""
import importlib.util
import json
import os
import sys
from pathlib import Path

def main():
    request=json.load(sys.stdin)
    repo=Path(os.environ['XIAOMI_OCR_REPO'])
    spec=importlib.util.spec_from_file_location('xiaomi_mcp',repo/'skills/xiaomi-ocr/mcp_ocr_server.py')
    pipeline=importlib.util.module_from_spec(spec);spec.loader.exec_module(pipeline)
    args={'max_tokens':int(os.environ.get('XIAOMI_OCR_MAX_TOKENS','3072'))}
    if request['pdf']:
        result=pipeline.ocr_pdf(pdf_path=request['path'], mode=request['mode'],max_pages=request['maxPages'],dpi=120,**args)
        # An explicitly bounded job must not make the unprocessed remainder invisible.
        import pypdfium2
        with pypdfium2.PdfDocument(request['path']) as document:result['totalPages']=len(document)
        if result['totalPages']>result['pages']:result['warning']=f"本次仅识别前{result['pages']}页，原PDF共有{result['totalPages']}页。"
    elif request['task']=='fields':
        result=pipeline.kie_image(image_path=request['path'],fields=request['fields'] or None,**args)
    elif request['task']=='question':
        result=pipeline.vqa_image(image_path=request['path'],question=request['question'])
    else:
        result=pipeline.ocr_image(image_path=request['path'],mode=request['mode'],**args)
    print('WORK_OCR_RESULT '+json.dumps(result,ensure_ascii=False),flush=True)

if __name__=='__main__': main()
