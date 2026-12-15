@echo off
REM Roda a bateria completa (A1, A3, A5) no Windows e junta os resultados num zip.
REM Uso: rodar_bateria.bat [limite]    (sem limite = todos os 131 casos)
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
set LIMITE=%1
if "%LIMITE%"=="" set LIMITE=0

REM 1. Python
set PY=
where py >nul 2>nul && set PY=py -3
if not defined PY where python >nul 2>nul && set PY=python
if not defined PY (
  echo [ERRO] Python nao encontrado. Instale o Python 3.11 ou mais novo em python.org
  echo        e marque "Add python.exe to PATH" na instalacao.
  pause & exit /b 1
)

REM 2. Chave da API (pedida com a digitacao escondida, nunca gravada em arquivo)
if not defined ANTHROPIC_API_KEY (
  for /f "usebackq delims=" %%k in (`powershell -NoProfile -Command "$s = Read-Host 'Cole a chave da API (sk-ant-...) e tecle Enter' -AsSecureString; [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))"`) do set "ANTHROPIC_API_KEY=%%k"
)
if not defined ANTHROPIC_API_KEY (
  echo [ERRO] Nenhuma chave informada.
  pause & exit /b 1
)

REM 3. Ambiente isolado e dependencias
if not exist .venv\Scripts\python.exe (
  echo Criando ambiente Python...
  %PY% -m venv .venv || (echo [ERRO] Falha ao criar o ambiente & pause & exit /b 1)
)
set VPY=.venv\Scripts\python.exe
echo Instalando dependencias...
%VPY% -m pip install -q --disable-pip-version-check --timeout 120 --retries 10 -r requirements.txt || (echo [ERRO] Falha no pip install & pause & exit /b 1)

REM 4. Teste rapido da chave
%VPY% -c "import anthropic; r = anthropic.Anthropic().messages.create(model='claude-opus-5-5', max_tokens=16, messages=[{'role':'user','content':'Responda apenas: ok'}]); print('Chave OK, modelo respondeu:', r.content[0].text)" || (echo. & echo [ERRO] A chamada de teste falhou. Diagnostico completo: & %VPY% tests\diagnostico.py > diagnostico.txt 2>&1 & type diagnostico.txt & echo. & echo Envie o arquivo diagnostico.txt na conversa. A chave nao aparece nele. & pause & exit /b 1)

REM 5. Bateria
if not exist tests\casos_a1.jsonl %VPY% tests\build_casos.py --dados dados
for %%A in (A1 A3 A5) do (
  echo.
  echo ===== Agente %%A =====
  %VPY% tests\run_bateria.py --dados dados --agente %%A --limite %LIMITE%
  %VPY% tests\avaliar_ultimo.py %%A
)

REM 6. Pacote de resultados para devolver
powershell -NoProfile -Command "Compress-Archive -Path logs\* -DestinationPath resultados_bateria.zip -Force"
echo.
echo Pronto. Envie o arquivo resultados_bateria.zip (nesta pasta) na conversa.
pause
endlocal
