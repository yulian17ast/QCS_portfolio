@echo off
chcp 65001 >nul
setlocal EnableExtensions
cd /d "%~dp0"
title Обновить сайт QCS

echo ================================================
echo   QCS - отправка новых работ на сайт
echo ================================================
echo.

rem --- Проверка: установлен ли Git ---
where git >nul 2>nul
if errorlevel 1 goto :nogit

rem --- Проверка: лежит ли файл в папке сайта ---
if not exist ".git" goto :norepo

git config core.quotepath off
git config core.autocrlf true

rem --- Имя автора коммитов (настраивается один раз) ---
set "HASMAIL="
for /f "delims=" %%e in ('git config user.email 2^>nul') do set "HASMAIL=%%e"
if not defined HASMAIL (
  git config user.name "QCS teacher"
  git config user.email "teacher@qcs.local"
)

echo [1/3] Проверяю изменения на сайте...
git pull --rebase --autostash
if errorlevel 1 goto :error
echo.

echo [2/3] Ищу новые и изменённые работы...
git add -A
git diff --cached --quiet
if not errorlevel 1 goto :nothing

echo.
echo Будут отправлены:
git diff --cached --name-status
echo.

for /f "delims=" %%d in ('powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-dd HH:mm'"') do set "NOW=%%d"
git commit -q -m "Update works %NOW%"
if errorlevel 1 goto :error

echo [3/3] Отправляю на сайт...
git push
if errorlevel 1 goto :error

echo.
echo ================================================
echo   ГОТОВО! Сайт обновится через 1-2 минуты.
echo ================================================
call :opensite
pause
exit /b 0

:nothing
echo.
echo Новых работ нет - отправлять нечего.
echo.
pause
exit /b 0

:nogit
echo Git не установлен на этом компьютере.
echo Сейчас откроется страница загрузки. Установите Git
echo со всеми настройками по умолчанию и запустите этот файл снова.
start "" "https://git-scm.com/download/win"
echo.
pause
exit /b 1

:norepo
echo Этот файл должен лежать в папке сайта портфолио,
echo рядом с index.html и папкой works.
echo Папку сайта нужно один раз скачать через GitHub Desktop:
echo File - Clone repository - portfolio.
echo.
pause
exit /b 1

:error
echo.
echo ОШИБКА: не получилось отправить работы.
echo - Проверьте интернет.
echo - Если просит войти в GitHub, войдите и запустите файл снова.
echo - Если ошибка повторяется, сделайте снимок экрана и пришлите его.
echo.
pause
exit /b 1

:opensite
for /f "delims=" %%u in ('powershell -NoProfile -Command "$u = git remote get-url origin; if ($u -match 'github\.com[:/]([^/]+)/([^/.]+)') { 'https://' + $Matches[1].ToLower() + '.github.io/' + $Matches[2] + '/' }"') do set "SITE=%%u"
if defined SITE (
  echo Открываю сайт: %SITE%
  start "" "%SITE%"
)
exit /b 0
