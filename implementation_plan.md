# Szkielet projektu NOtrash

Plan zakłada implementację pełnej struktury projektu według wytycznych z `README.md`. Zostaną zaimplementowane oba moduły: **Windows Debloater** oraz **Android Debloater**.

## User Review Required

> [!IMPORTANT]
> Przejrzyj planowaną architekturę systemu i zawartość plików do wygenerowania. System użyje modułu `tkinter` do budowy interfejsu graficznego (GUI) oraz `subprocess` do wykonywania komend powłoki (PowerShell oraz ADB). Akceptacja umożliwi jednoczesne powołanie całej struktury katalogów i plików z podstawową funkcjonalnością.

## Proposed Changes

### Struktura bazowa
Utworzenie dwóch izolowanych modułów w folderach `windows/` i `android/` z oddzielnymi zależnościami i logiką.

### Moduł: Android Debloater (Python + ADB)

Wykorzystuje `tkinter` do GUI oraz `adb` do komunikacji z podłączonym urządzeniem.
#### [NEW] [main.py](file:///c:/Users/atona/Documents/GitHub/NOtrash/android/main.py)
Punkt wejścia do aplikacji. Definiuje GUI (tkinter), wczytuje plik _packages.json_ oraz spina interfejs z logiką rdzeniową. Uruchamia okno na poziomie usera, pokazuje listę check-boxów na każdy pakiet.

#### [NEW] [requirements.txt](file:///c:/Users/atona/Documents/GitHub/NOtrash/android/requirements.txt)
Poda podstawowe pakiety (jeśli wystąpią jakieś dodatkowe względem czystego Pythona). M.in. wbudowany _tkinter_.

#### [NEW] [packages.json](file:///c:/Users/atona/Documents/GitHub/NOtrash/android/config/packages.json)
Przykładowa baza bloatware (np. com.facebook.system, com.miui.analytics).

#### [NEW] [adb_client.py](file:///c:/Users/atona/Documents/GitHub/NOtrash/android/core/adb_client.py)
Komunikacja z adb. Implementacja weryfikacji podłączenia urządzenia via USB (wywołanie `adb devices`).

#### [NEW] [packages.py](file:///c:/Users/atona/Documents/GitHub/NOtrash/android/core/packages.py)
Implementacja metod `uninstall` i alternatywy `disable-user`. Przechwytuje wyjątki, jeśli producent blokuje oprogramowanie po poleceniach `adb shell pm`.

#### [NEW] [backup.py](file:///c:/Users/atona/Documents/GitHub/NOtrash/android/core/backup.py)
Implementacja pełnego zrzutu obecnych pakietów na telefonie i zapis do folderu `/backup` z timestampem. Posiada też tryb z `--restore` z wiersza poleceń.

---

### Moduł: Windows Debloater (Python + PowerShell + Winget)

Narzędzie dla systemów Windows z uprawnieniami administratora i backupem rejestru.

#### [NEW] [main.py](file:///c:/Users/atona/Documents/GitHub/NOtrash/windows/main.py)
Brama wejściowa. Inicjuje GUI, sprawdza uprawnienia administratora. Wczytuje `.json` z zadaniami (tasks). Wspiera tryb `--dry-run`.

#### [NEW] [requirements.txt](file:///c:/Users/atona/Documents/GitHub/NOtrash/windows/requirements.txt)
Odpowiednie biblioteki Python do ewentualnego GUI i procesowania dla Windows.

#### [NEW] [tasks.json](file:///c:/Users/atona/Documents/GitHub/NOtrash/windows/config/tasks.json)
Konfiguracja poleceń do deaktywacji Cortany, śledzenia danych diagnostycznych oraz telemetrii.

#### [NEW] [engine.py](file:///c:/Users/atona/Documents/GitHub/NOtrash/windows/core/engine.py)
Moduł główny logiki zarządzający wywoływaniem poleceń per-grupa: `apps.py`, `privacy.py`, `services.py`. Zapisuje plik `.reg` do folderu `/backup` przez wbudowane komendy przed modyfikacjami. Loguje wyniki.

#### [NEW] [apps.py](file:///c:/Users/atona/Documents/GitHub/NOtrash/windows/core/apps.py)
Zdejmuje preinstalowane paczki via `winget uninstall --silent`.
#### [NEW] [privacy.py](file:///c:/Users/atona/Documents/GitHub/NOtrash/windows/core/privacy.py)
Zmienia flagi lokalnego rejestru (telemetria, przesyłanie info).
#### [NEW] [services.py](file:///c:/Users/atona/Documents/GitHub/NOtrash/windows/core/services.py)
Zatrzymuje/Wyłącza autostart dla procesów telemetrycznych Microsoftu poprzez komendy PowerShell.

## Open Questions

- W dokumencie brakuje spisu bibliotek do zadeklarowania w `requirements.txt`. Dla czystego kodu `tkinter` i wewnętrznych modułów systemowych wystarczyłaby pusta lista w requirements albo jej brak. Zadeklarować tam określone lintery czy pozostawić pusty plik?
- Jakie domyślne powłoki wywoływać w aplikacji desktopowej Windows do odczytu danych diagnostycznych? Python `winreg` czy surowy `PowerShell` przez moduł `subprocess`? (Dokument zaleca wykonanie: `PowerShell | operacje systemowe`, więc domyślnie użyję `subprocess`).

## Verification Plan

### Manual Verification
- Uruchomienie skryptów poświadczone z wymaganym `python windows/main.py` oraz `python android/main.py`.
- Weryfikacja działania w trybach dry run, uruchomienia GUI oraz bezbłędnego generowania backupów deklamowanych w configu.
