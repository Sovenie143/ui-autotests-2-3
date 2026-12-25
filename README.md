# Практическая работа 2.3. Интеграция в CI/CD и отчётность

**Цель:** настроить автоматический запуск исходного набора Selenium/pytest при изменениях в Git-репозитории, сохранять JUnit XML и исходные данные Allure, формировать HTML-отчёт и сравнивать последовательный и параллельный запуск.

## 1. Подготовка проекта

За основу взят проект практической работы 2.2 из архива пользователя. Сайт для тестирования: https://the-internet.herokuapp.com/.

Структура:

```text
ui-autotests-2-3/
├── .github/
│   └── workflows/
│       └── tests.yml
├── .gitlab-ci.yml
├── .gitignore
├── conftest.py
├── pages/
│   └── login_page.py
├── tests/
│   ├── test_drag_drop.py
│   ├── test_frames.py
│   ├── test_locators.py
│   └── test_popups.py
├── pytest.ini
├── requirements.txt
└── README.md
```

Сохранены восемь исходных тестов и Page Object. В `conftest.py` добавлены:
- headless-режим при `CI=true` или `HEADLESS=1`;
- запуск отдельного Chrome/Chromium для каждого теста;
- закрытие браузера после теста;
- настройка тайм-аута загрузки страниц;
- общий pytest hook для вложения PNG при падении теста (до закрытия браузера).

В `requirements.txt` зафиксированы версии четырёх основных зависимостей: selenium, pytest, allure-pytest, pytest-xdist. В Git не добавляются виртуальное окружение, кэш, результаты тестов и файлы окружения. Учебные тесты не требуют паролей и токенов.

## 2. Локальный запуск (Windows, PowerShell)

Установите Python 3.12, Git и Google Chrome. При наличии более старой версии Python можно проверить совместимость, однако CI настроен на 3.12.

Распакуйте архив, в терминале перейдите в каталог проекта. Если команда `py -3.12` не находится, сначала установите нужную версию Python или используйте соответствующий интерпретатор IDE.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest --collect-only -q
```

Если PowerShell блокирует активацию, можно не менять политику исполнения, а выполнять команды через `.\.venv\Scripts\python.exe` вместо `python`.

Последовательный запуск с двумя типами результатов:

```powershell
python -m pytest -v --junitxml=report.xml --alluredir=allure-results --clean-alluredir
Get-Item report.xml
Get-ChildItem allure-results
```

В терминале должно быть перечислено восемь тестов. Итоговый статус зависит от доступности учебного сайта, браузера и прохождения проверок.

Если установлен Allure CLI (в обоих CI используется версия 2.43.0), проверьте:

```powershell
java -version
allure --version
allure generate allure-results -o allure-report --clean
allure open allure-report
```

Allure CLI отличается от Python-пакета allure-pytest: плагин создаёт исходные данные, CLI преобразует их в HTML-отчёт. Если CLI не установлен, но есть Java (например, 17) и Node.js с npm, можно установить CLI командой `npm install -g allure-commandline@2.43.0`. Либо скачайте исходные результаты и сформируйте отчёт на машине преподавателя. Файл `allure-report/index.html` не следует просто открывать двойным щелчком: для корректной загрузки данных запускайте `allure open allure-report`.

Для проверки в режиме CI локально:

```powershell
$env:HEADLESS = "1"
python -m pytest -v --junitxml=report.xml --alluredir=allure-results --clean-alluredir
```

После окончания проверки переменную можно удалить: `Remove-Item Env:HEADLESS`.

## 3. Создание Git-репозитория с нуля

Создайте два **пустых** удалённых проекта, один на GitHub, второй на GitLab. При создании не добавляйте автоматически README, .gitignore или лицензию: локальный проект уже создан, а независимая начальная история может привести к конфликту при push.

- GitHub: https://github.com/new — New repository, имя, например `ui-autotests-2-3`.
- GitLab: https://gitlab.com/projects/new — Create blank project, то же имя, отключите Initialize repository with a README.

В корне распакованного проекта:

```powershell
git --version
git init -b main
git config user.name "Ваше имя"
git config user.email "Ваш email"
git add .
git status
git commit -m "Configure pytest CI and Allure reports"
```

Если Git уже настроен, команды user.name и user.email можно пропустить. Если Git сообщает, что `git init -b main` не поддерживается, выполните `git init`, а после первого коммита — `git branch -M main`.

Добавьте оба удалённых адреса, заменив значения на адреса ваших проектов:

```powershell
git remote add github https://github.com/ВАШ_ЛОГИН/ui-autotests-2-3.git
git remote add gitlab https://gitlab.com/ВАШ_ЛОГИН_ИЛИ_ГРУППА/ui-autotests-2-3.git
git remote -v
git push -u github main
git push gitlab main
```

Для вложенных групп GitLab скопируйте полный HTTPS URL из интерфейса проекта. При запросе авторизации воспользуйтесь Git Credential Manager, браузерной авторизацией или токеном в предусмотренном сервисом механизме. Не вставляйте токен в URL, YAML, команду с паролем или README.

## 4. GitHub Actions

Файл: `.github/workflows/tests.yml`. Workflow реагирует на push и pull_request и работает на ubuntu-latest:
1. Получает код.
2. Устанавливает Python 3.12, Java 17 и Node.js 22.
3. Устанавливает Python-зависимости и Allure CLI.
4. Проверяет наличие Chrome и ChromeDriver (использует установленные на стандартном Ubuntu runner версии).
5. Запускает pytest в headless-режиме.
6. Генерирует Allure Report независимо от статуса pytest.
7. Сохраняет report.xml, allure-results/ и allure-report/ в одном артефакте `test-results` на 7 дней.

В GitHub откройте Actions → Python tests → нужный запуск → job tests.
Просмотрите шаг Run pytest: там видно результаты каждого теста. Внизу страницы запуска в разделе Artifacts скачайте test-results. Распакуйте архив и откройте из каталога, где находятся результаты:

```powershell
allure open allure-report
```

При наличии только исходных результатов: `allure serve allure-results`.

Ключевое условие `if: ${{ always() }}` позволяет выполнять генерацию и загрузку после неуспешного pytest. Ошибка pytest по-прежнему приводит к красному статусу job, а не скрывается с помощью continue-on-error.

## 5. GitLab CI

Файл: `.gitlab-ci.yml`. В нём:
- workflow: rules разрешает запуск при push и merge request; если для ветки уже создан MR, обычный push-pipeline подавляется в пользу MR-pipeline, чтобы избежать дублей;
- stages: test задаёт единственную стадию;
- job pytest работает в образе Python 3.12 на Debian Bookworm;
- before_script устанавливает Chromium, соответствующий ChromeDriver, Java, Node.js, npm и зависимости;
- script запускает pytest;
- after_script генерирует HTML-отчёт даже после обычного падения pytest;
- artifacts: when: always сохраняет доступные отчёты при успехе и неуспехе;
- reports: junit позволяет GitLab отображать статистику тестов.

Откройте Build → Pipelines, выберите pipeline и job pytest. Изучите лог, статус и раздел job artifacts (Download/Browse); в pipeline или merge request откройте вкладку Tests, если она доступна. Скачайте архив, распакуйте и откройте Allure командой `allure open allure-report`.

Для этого варианта нужен Linux/Docker-совместимый GitLab Runner с доступом к пакетным репозиториям Debian, PyPI, npm и тестируемому сайту. Если job долго имеет статус pending, проверьте доступность и назначение runner в Settings → CI/CD → Runners. На GitLab.com могут потребоваться доступные CI/CD minutes и подтверждение аккаунта.

## 6. Намеренное падение одного UI-теста (оба сервиса)

Чтобы не оставлять ошибку в основной ветке, выполните эксперимент в отдельной ветке:

```powershell
git switch -c demo-failure
```

В `tests/test_locators.py`, в функции `test_css_and_xpath`, временно измените последнюю проверку с

```python
assert css_button.text == "Login"
```

на

```python
assert css_button.text == "WRONG"
```

Сохраните файл, затем:

```powershell
git add tests/test_locators.py
git commit -m "Demonstrate failure and saved reports"
git push -u github demo-failure
git push gitlab demo-failure
```

В обоих CI изучите новый запуск. При исправном окружении ожидается ошибка AssertionError, поскольку фактический текст кнопки Login не совпадает с WRONG. Job должен завершиться со статусом failed, но шаги формирования и сохранения Allure должны выполниться. В Allure выберите test_css_and_xpath: в деталях неуспешного теста должно быть вложение failure-screenshot (если браузер смог снять экран).

Для проверки событий pull request/merge request создайте PR на GitHub и MR на GitLab из demo-failure в main; **не сливайте ошибочный тест**. В GitHub Actions и GitLab Pipelines должен появиться запуск для PR/MR. Если GitLab показывает только MR-pipeline после дальнейших push, это нормальная работа правила против дублирования.

Восстановите правильную проверку не изменяя историю вручную:

```powershell
git revert --no-edit HEAD
git push github demo-failure
git push gitlab demo-failure
```

Такой revert отменяет последний коммит с намеренным падением (выполняйте его сразу после этого коммита, если других коммитов нет). Дождитесь повторного запуска, затем закройте PR/MR без слияния. Вернитесь в main:

```powershell
git switch main
```

Не удаляйте ветку/артефакты до того, как сделаете скриншоты для сдачи.

## 7. Параллельное выполнение

Сравните запуски в одинаковом режиме браузера и без других тяжёлых задач:
```powershell
$env:HEADLESS = "1"
$seq = Measure-Command { python -m pytest -v --junitxml=report.xml --alluredir=allure-results --clean-alluredir | Out-Host }
$seqCode = $LASTEXITCODE
$par = Measure-Command { python -m pytest -n 2 -v --junitxml=report-parallel.xml --alluredir=allure-results-parallel --clean-alluredir | Out-Host }
$parCode = $LASTEXITCODE
"Sequential: $([math]::Round($seq.TotalSeconds, 2)) s, exit=$seqCode"
"Parallel: $([math]::Round($par.TotalSeconds, 2)) s, exit=$parCode"
Remove-Item Env:HEADLESS
```

Также можно запустить команды отдельно и сравнить строку pytest `... in X.XXs`. Запуски должны включать один и тот же набор тестов. При успешных результатах рассчитайте ускорение `Tпослед / Tпарал` и сокращение времени `(1 - Tпарал / Tпослед) * 100%`. Если параллельный режим медленнее, это допустимый результат: запуск двух процессов и браузеров тоже требует ресурсов.

| Режим | Тестов | Passed | Failed/errors | Время, с |
|---|---:|---:|---:|---:|
| Последовательный | 8 | заполнить | заполнить | заполнить |
| Параллельный, 2 worker | 8 | заполнить | заполнить | заполнить |

Дополнительное задание: тесты разделены маркерами в pytest.ini и в файлах тестов.

```powershell
python -m pytest -m smoke -v
python -m pytest -m regression -v
```

Smoke: проверка элементов Login, явного ожидания и JavaScript alert (3 теста). Regression: оставшиеся 5 тестов. Полный regression в широком смысле — весь набор из 8 тестов.

Риски параллельного запуска:
- конфликт общих изменяемых данных / файлов;
- зависимость одного теста от результата другого;
- недостаток памяти и CPU для двух браузеров;
- одновременные обращения к учебному сайту.

Здесь браузер создаётся отдельно для каждого теста (scope=function), тесты сами загружают нужные страницы, не зависят от порядка, не изменяют общие учётные записи, а Allure автоматически присваивает вложениям уникальные имена. Не используем общий screenshot.png.

## 8. Скриншот при ошибке

Реализован общий `pytest_runtest_makereport` в conftest.py:
- hook получает отчёт фазы выполнения;
- при `report.when == "call" and report.failed` из item.funcargs берётся браузер;
- `allure.attach(browser.get_screenshot_as_png(), ...)` сохраняет PNG;
- фикстура закроет браузер после этого.

Если браузер не запустился или уже недоступен, скриншот не может быть получен; это не должно скрывать первоначальную ошибку. У UI-тестов могут быть открыты диалоги, препятствующие созданию скриншота.

## 9. Уведомления

Учебный webhook отсутствует. Реальное уведомление не отправляется.

Схема интеграции: CI завершает проверки → вычисляется итоговый статус → по HTTPS POST на webhook отправляются название проекта, статус и ссылка на job/pipeline. В GitHub URL хранится как Actions Secret, в GitLab — как защищённая/маскируемая CI/CD Variable (настройки доступа выбираются с учётом веток и pipeline). В уведомления нельзя помещать сам webhook, пароли, API-токены, персональные данные и содержимое секретных переменных. Подключать мессенджер и имитировать отправку без webhook не требуется.

## 10. Контрольные вопросы

1. **Что запускает workflow и где хранится конфигурация?** Workflow запускается определённым событием (push, pull_request, расписание и др.). В GitHub Actions конфигурация находится в `.github/workflows/*.yml`, в GitLab CI — в `.gitlab-ci.yml` в корне проекта. Настроены события push и PR/MR.

2. **Чем job отличается от stage и step?** Job — отдельная задача, исполняемая runner; stage в GitLab объединяет несколько задач в логическую стадию; step в GitHub — отдельное действие или команда внутри job. Pipeline/workflow описывает весь процесс.

3. **Чем cache отличается от artifacts?** Cache нужен для ускорения будущих запусков (например, повторно использует скачанные пакеты). Artifacts — сохраняемые результаты конкретного job, например JUnit XML, HTML-отчёт и вложения.

4. **Почему результаты сохраняют при неуспешном job?** Именно при ошибке нужны диагностические сведения: название теста, traceback, скриншот и логи. Без них команда не сможет удобно локализовать причину. Для этого используют always() или artifacts: when: always.

5. **Что такое allure-results и allure-report?** allure-results — исходные JSON-файлы результатов и контейнеров, вложения и служебные данные, а allure-report — сгенерированный Allure CLI HTML-отчёт, удобный для просмотра и анализа.

6. **Какие проблемы возникают при параллельном запуске?** Гонки данных, конфликты общих файлов, зависимость от порядка, конкуренция за ресурсы, нестабильность внешнего сайта. Требуются независимые браузеры и данные, уникальные пути файлов, корректные ожидания.

7. **Какие данные нельзя помещать в отчёты и уведомления?** Пароли, токены, ключи, cookies и идентификаторы сессий, персональные и конфиденциальные данные, закрытые URL с секретами. Скриншоты и логи необходимо проверять на отсутствие такой информации.

## 11. Что приложить к отчёту для сдачи

- Скриншот последовательного запуска и каталога allure-results.
- Скриншот параллельного запуска и заполненная таблица длительностей.
- Скриншоты успешных запусков GitHub Actions и GitLab.
- Скриншоты упавшего job с сохранёнными артефактами.
- Скриншот Allure с ошибкой и failure-screenshot.
- Скриншот PR/MR pipeline, если преподаватель требует.
- Ответы на контрольные вопросы и краткий вывод по своим результатам.

## 12. Проверка подготовленного проекта

Подробности проверки в этой среде приведены в конце README. Запуски на собственных GitHub/GitLab runner необходимо выполнить после создания репозиториев и авторизации в сервисах, поскольку конфигурации сами по себе не подтверждают фактический успешный pipeline.

Ссылки на документацию:
- https://docs.github.com/actions
- https://docs.gitlab.com/ci/yaml/workflow/
- https://allurereport.org/docs/pytest/
- https://pytest-xdist.readthedocs.io/

**Результаты технической проверки в данной среде:**

- Установка всех закреплённых Python-зависимостей — успешна.
- Установлен и запущен Allure CLI 2.43.0.
- Оба YAML-файла синтаксически разобраны.
- Обнаружены 8 UI-тестов: smoke — 3, regression — 5.
- Последовательный запуск: 8 ошибок при создании браузерной сессии, 2,77 с, код завершения 1.
- Параллельный запуск (2 worker): 8 ошибок при создании браузерной сессии, 1,45 с, код завершения 1.
- Для каждого запуска создан JUnit XML и 8 JSON-результатов Allure со статусом broken; HTML-отчёт сгенерирован из исходных результатов.
- Отдельная проверка общего hook с имитированным драйвером подтвердила: намеренно неуспешная проверка сохраняет PNG-вложение failure-screenshot. Это техническая проверка механизма, а не скриншот реального интерфейса.

В данной исполнительной среде Chrome не смог запуститься, поскольку ограничено создание сокета браузера (Operation not permitted). Selenium вернул SessionNotCreatedException. Ошибки произошли **до выполнения тела тестов**. Поэтому нельзя утверждать, что UI-тесты прошли, и нельзя делать вывод об ускорении по этим временам. Фактические значения следует получить в Windows или CI runner, отдельно от диагностики данной среды.

**Вывод:** подготовлены два сценария CI, конфигурация последовательного и параллельного запуска, сохранение исходных результатов и HTML-отчётов при неуспехе, общий механизм создания вложений. Для завершения практической демонстрации необходимо создать два удалённых проекта, выполнить команды push, проверить успешные и намеренно неуспешные запуски и зафиксировать полученные результаты. Уведомления рассмотрены теоретически из-за отсутствия webhook.
