# beguest-site

Site da BeGuest Temporada. Os anúncios são copiados todo dia da Central de reservas e o blog ganha um artigo por semana.

- `site/`: páginas prontas, publicadas pelo Netlify. Não edite à mão: são refeitas a cada envio.
- `dados.json`, `fotos/` e `mini/`: anúncios, datas ocupadas e fotos, vindos da central.
- `blog/`: um arquivo por artigo. `modelo/`: aparência do site.
- `ferramentas/gerar.py`: monta o `dados.json`. `montar.py` e `textos.py`: montam as páginas. `conferir.py`: QA de segurança. `publicar.py`: único caminho de envio, só com o QA aprovado.

Este repositório é público. Aqui só entra o que já aparece no site.
