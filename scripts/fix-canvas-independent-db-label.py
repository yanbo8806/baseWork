from pathlib import Path
p=Path(__file__).resolve().parent/'canvas-browser.cjs';s=p.read_text('utf8').replace("f.getByTitle('名称: Work 项目开发库（演示）',{exact:true})", "f.getByTitle(/^名称: Work 项目开发库(（演示）)?$/)");p.write_text(s,'utf8')
