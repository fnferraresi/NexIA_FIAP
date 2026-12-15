# Como rodar a bateria de testes no Windows

São 131 casos (54 do A1, 47 do A3 e 30 do A5), rodando no modelo `claude-opus-5-5` com chamadas reais às ferramentas sobre os dados da Olist. Tudo acontece dentro desta pasta.

## 1. Instale o Python (só na primeira vez)

1. Baixe o Python 3.12 ou mais novo em https://www.python.org/downloads/windows/
2. Na primeira tela do instalador, marque **"Add python.exe to PATH"** e clique em **Install Now**.

## 2. Descompacte o pacote

Clique com o botão direito em `bateria_fase3.zip` → **Extrair tudo...** Escolha uma pasta simples, por exemplo `C:\olist`. Vai surgir a pasta `C:\olist\fase3`.

## 3. Tenha a chave da API em mãos

Use uma chave **nova** do Console (https://console.anthropic.com/settings/keys). Se a chave antiga ainda estiver ativa no Console, revogue-a, porque ela ficou visível no GitHub.

A chave **não é gravada em nenhum arquivo**: o script pede a chave quando começa, a digitação fica escondida e ela some quando a janela fecha.

## 4. Rode

1. Abra a pasta `fase3` e dê dois cliques em **`rodar_bateria.bat`**.
2. Quando aparecer "Cole a chave da API", clique com o botão direito na janela para colar (nada aparece na tela, é normal) e tecle **Enter**.
3. O script cria um ambiente Python, instala as dependências, faz uma chamada de teste ("Chave OK...") e então roda A1, A3 e A5, mostrando cada caso na tela.
4. Deixe a janela aberta até aparecer **"Pronto"**. A bateria completa pode levar bastante tempo, porque cada caso faz várias chamadas ao modelo.

Quer conferir o custo antes? Rode primeiro só 1 caso por agente: abra o Prompt de Comando na pasta `fase3` (digite `cmd` na barra de endereço do Explorer e tecle Enter) e execute `rodar_bateria.bat 1`. Veja o consumo no Console e depois rode a bateria completa com dois cliques.

## 5. Devolva os resultados

Ao terminar, o script cria **`resultados_bateria.zip`** dentro da pasta `fase3`. Envie esse arquivo aqui no projeto. Com ele eu preencho a seção 8.5 do relatório com os números reais e guardo os logs como evidência.

## Se algo der errado

| Mensagem | O que fazer |
|---|---|
| Python não encontrado | Reinstale o Python marcando "Add python.exe to PATH" e abra o `.bat` de novo. |
| A chamada de teste falhou | O script gera `diagnostico.txt` com a resposta completa da API (a chave não aparece). Envie esse arquivo aqui. |
| O `.bat` fecha na hora | Abra o `cmd` na pasta `fase3`, rode `rodar_bateria.bat` por lá e me mande um print da mensagem. |
| A janela parou no meio | Rode de novo. Os logs incompletos também entram no zip; eu uso só a execução mais recente completa. |

Plano B, se o pedido da chave não funcionar: no `cmd` aberto na pasta `fase3`, digite `set ANTHROPIC_API_KEY=sk-ant-...` (com a sua chave), tecle Enter e em seguida `rodar_bateria.bat`. Assim a chave fica só naquela janela.
