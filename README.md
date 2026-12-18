<p align="center">
  <a href="assets/overview-static.webp" title="Abrir versão estática"><img src="assets/overview.webp" width="100%" alt="Alexandre Sousa · Engenharia de IA e Ciência de Dados · Brasília, DF"></a>
</p>

<p align="center">
  <a href="https://alexandre-sousa.vercel.app/"><img src="assets/portfolio.svg" width="116" alt="Portfólio"></a>
  <a href="https://www.linkedin.com/in/alexandre-psousa/"><img src="assets/linkedin.svg" width="116" alt="LinkedIn"></a>
  <a href="https://alexandre-sousa.vercel.app/curriculo-alexandre-pereira.pdf"><img src="assets/curriculo.svg" width="116" alt="Currículo em PDF"></a>
</p>

<p>Sou formado em <strong>Análise e Desenvolvimento de Sistemas</strong> e atualmente curso <strong>Ciência de Dados</strong>. Estou construindo minha trajetória profissional na interseção entre <strong>Desenvolvimento de Software, Dados e Inteligência Artificial</strong>.</p>

<p>Como residente em Inteligência Artificial no <strong>Instituto de Pesquisas Eldorado</strong>, venho aprofundando meus conhecimentos em Python, Machine Learning, Deep Learning, modelos de linguagem (LLMs) e IA Generativa, aliando fundamentos teóricos à resolução de problemas reais por meio da metodologia Challenge Based Learning (CBL).</p>

<h2><img src="https://raw.githubusercontent.com/aleesousa/aleesousa/948cda52efeddcf6dda98f3552e50a3caa610391/assets/projetos.svg" alt="Projetos em destaque" height="32"></h2>

<p align="center">
  <a href="https://bsbora-demo.wittytree-5ccf34a7.northcentralus.azurecontainerapps.io/"><img src="https://raw.githubusercontent.com/aleesousa/aleesousa/a005f717e203c822283ad5684ca3964598b32107/assets/bsbora.svg" width="382" alt="BsBora · Abrir a demonstração do planejador de passeios no Distrito Federal"></a>
  <a href="https://confere-ai-chi.vercel.app/"><img src="https://raw.githubusercontent.com/aleesousa/aleesousa/a005f717e203c822283ad5684ca3964598b32107/assets/confereai.svg" width="382" alt="ConfereAI · Abrir a demonstração da análise de notícias com evidências e nove critérios de confiança"></a>
  <br>
  <a href="https://www.linkedin.com/feed/update/urn:li:activity:7456010639371583488/"><img src="https://raw.githubusercontent.com/aleesousa/aleesousa/a005f717e203c822283ad5684ca3964598b32107/assets/pipeline.svg" width="382" alt="Data Insights Pipeline · Ver a apresentação no LinkedIn sobre coleta de dados por API e geração de relatórios com IA"></a>
  <a href="https://github.com/aleesousa/Triagem-TI"><img src="https://raw.githubusercontent.com/aleesousa/aleesousa/a005f717e203c822283ad5684ca3964598b32107/assets/triagem.svg" width="382" alt="Triagem-TI · Ver no GitHub o projeto em desenvolvimento para classificar e priorizar chamados pelo texto"></a>
</p>

<h2><img src="https://raw.githubusercontent.com/aleesousa/aleesousa/948cda52efeddcf6dda98f3552e50a3caa610391/assets/tecnologias.svg" alt="Tecnologias" height="32"></h2>

<ul>
  <li><strong>Linguagens e dados:</strong> Python, SQL, Pandas, NumPy.</li>
  <li><strong>Machine Learning e Deep Learning:</strong> Scikit-learn, PyTorch, TensorFlow, Keras, XGBoost/LightGBM.</li>
  <li><strong>LLMs e aplicações de IA:</strong> APIs de modelos (OpenAI, Anthropic, Gemini), LangChain, RAG (busca aumentada por recuperação), embeddings, fine-tuning, avaliação de modelos.</li>
  <li><strong>MLOps e nuvem:</strong> Docker, Git, FastAPI, MLflow, AWS / Azure.</li>
</ul>

<h2><img src="https://raw.githubusercontent.com/aleesousa/aleesousa/948cda52efeddcf6dda98f3552e50a3caa610391/assets/github.svg" alt="Atividade no GitHub" height="32"></h2>

<p align="center">
  <a href="https://github.com/aleesousa?tab=overview"><img src="assets/atividade.svg" width="100%" alt="Circuito de contribuições de @aleesousa nas últimas 52 semanas. Os dias ativos enviam pulsos ao processador AS."></a>
</p>

<details>
<summary><sub>Como este perfil funciona</sub></summary>

<br>

Este repositório é o README de perfil do GitHub. Tudo o que aparece acima é HTML simples com imagens da pasta [`assets/`](assets/).

| Arquivo | Função |
| --- | --- |
| [`README.md`](README.md) | Conteúdo da página de perfil. |
| [`assets/`](assets/) | Abertura animada (`overview.webp`, com versão estática `overview-static.webp`), botões, títulos das seções e cards dos projetos em SVG. |
| [`scripts/overview.py`](scripts/overview.py) | Gera `assets/overview.webp` a partir do GIF de abertura: corta a faixa de legenda, troca o painel final pelo nome montado por raios, com letras recortadas do alfabeto de grafite, e segura o último quadro. Rode `python scripts/overview.py caminho/do/gif caminho/do/alfabeto.png`. |
| [`scripts/atividade.py`](scripts/atividade.py) | Lê o calendário público de contribuições e desenha `assets/atividade.svg`, o circuito animado. Usa apenas a biblioteca padrão do Python. |
| [`.github/workflows/atividade.yml`](.github/workflows/atividade.yml) | Roda o script todo dia às 04h17 (Brasília), em pushes que alteram o script e sob demanda, e faz commit do SVG só quando ele muda. |

As letras do nome na abertura vêm da [coleção de letras do alfabeto de graffiti criativo](https://www.magnific.com/br/vetores-gratis/colecao-de-letras-do-alfabeto-de-graffiti-criativo_19256061.htm), vetor gratuito da Freepik/Magnific.

**Gerar o circuito localmente**

```bash
python3 scripts/atividade.py
```

Se o calendário vier incompleto ou com lacunas, o script para com erro e mantém o SVG anterior.

**Atualizar a página**

- Novo projeto: crie um card SVG em `assets/` e adicione um `<a><img></a>` na seção de projetos com um `alt` descritivo.
- Nova tecnologia: edite a lista da seção de tecnologias.
- Para rodar a atualização do circuito na hora: **Actions → Atualizar circuito de contribuições → Run workflow**.

</details>
