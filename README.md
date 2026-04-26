# NOtrash (Debloater)

Narzędzia do usuwania zbędnego oprogramowania i wyłączania funkcji śledzących dane użytkownika — dla Windowsa i Androida.

## Spis treści
- [Moduły](#moduły)
- [Struktura repo](#struktura-repo)
- [Android Debloater](#android-debloater)
- [Windows Debloater](#windows-debloater)

## Moduły

| Moduł | Opis | Technologia |
|---|---|---|
| Android | usuwanie bloatware z telefonów Android | Python + ADB |
| Windows | usuwanie bloatware z Windows 10/11 | Python + PowerShell + winget |

## Struktura repo

```text
NOtrash/
├── windows/
│   ├── main.py
│   ├── config/
│   ├── core/
│   ├── logs/
│   └── backup/
└── android/
    ├── main.py
    ├── config/
    ├── core/
    ├── logs/
    └── backup/
```

W tym repozytorium połączono dwa moduły działające niezależnie — możesz używać tylko Windowsa, tylko Androida, albo obu.

---

# Android Debloater

Narzędzie do usuwania zbędnych aplikacji preinstalowanych przez producenta urządzenia lub operatora — bez rootowania telefonu.

Działa przez **ADB** (Android Debug Bridge) — narzędzie Google do komunikacji między komputerem a telefonem po USB lub przez Wi-Fi.

## Cel projektu - Android

Producenci telefonów (Samsung, Xiaomi, Oppo itd.) oraz operatorzy komórkowi instalują dziesiątki aplikacji, których nie można odinstalować standardową metodą. Część z nich działa w tle i zużywa baterię, RAM i dane. Ten moduł pozwala je bezpiecznie wyłączyć lub usunąć dla bieżącego użytkownika — bez utraty gwarancji i bez roota.

## Wymagania - Android

- komputer z systemem Windows / Linux / macOS
- Python 3.10+
- `adb` — Android Debug Bridge (część Android SDK Platform Tools)
- telefon z Androidem 5.0+
- włączone **Opcje programisty** i **Debugowanie USB** na telefonie

## Jak włączyć debugowanie USB

1. Ustawienia → O telefonie → kliknij **Numer kompilacji** 7 razy
2. Wróć do Ustawień → pojawią się **Opcje programisty**
3. Włącz **Debugowanie USB**
4. Podłącz telefon kablem USB i zatwierdź połączenie na ekranie telefonu

## Instalacja - Android

```bash
# Sklonuj repo (jeśli nie masz jeszcze)
git clone https://github.com/TWOJ_LOGIN/NOtrash.git
cd NOtrash/android

pip install -r requirements.txt
```

Pobierz Android SDK Platform Tools (samo ADB, bez całego Android Studio):
https://developer.android.com/tools/releases/platform-tools

Dodaj folder z `adb.exe` do zmiennej PATH lub umieść go bezpośrednio w folderze `android/`. Skrypt automatycznie podniesie ścieżkę środowiskową w locie.

## Uruchomienie - Android

```bash
python main.py
```

Skrypt automatycznie wykryje podłączone urządzenie przez `adb devices`.

## Jak działa - Android

1. `adb_client.py` wykrywa podłączone urządzenie i weryfikuje połączenie.
2. GUI wczytuje `config/packages.json` i wyświetla listę pakietów z checkboxami.
3. `backup.py` zapisuje pełną listę zainstalowanych pakietów do `backup/` przed jakąkolwiek zmianą.
4. Dla każdego zaznaczonego pakietu `packages.py` wykonuje jedną z dwóch komend:

```bash
# Usunięcie dla bieżącego użytkownika (bez roota, odwracalne)
adb shell pm uninstall --user 0 com.nazwa.aplikacji

# Wyłączenie pakietu (jeśli uninstall nie działa)
adb shell pm disable-user --user 0 com.nazwa.aplikacji
```

## Różnica: uninstall vs disable

| Metoda | Efekt | Odwracalne? |
|---|---|---|
| `pm uninstall --user 0` | usuwa dla bieżącego użytkownika, dane systemowe zostają | tak — przez przywrócenie ustawień fabrycznych lub `pm install-existing` |
| `pm disable-user --user 0` | wyłącza aplikację, nie uruchamia się | tak — `pm enable` |

Skrypt domyślnie próbuje `uninstall`, a jeśli się nie powiedzie — cofa do `disable`.

## Cofanie zmian - Android

```bash
# Przywrócenie konkretnej aplikacji
adb shell cmd package install-existing com.nazwa.aplikacji

# Przywrócenie wszystkich — skrypt pomocniczy
python core/backup.py --restore backup/packages_YYYY-MM-DD.txt
```

## Stos technologiczny - Android

| Warstwa | Technologia | Rola |
|---|---|---|
| GUI | Python + tkinter | interfejs użytkownika |
| Logika | Python | orchestracja zadań |
| Wykonanie | ADB (shell) | komunikacja z telefonem |
| Konfiguracja | JSON | lista pakietów |

## Bezpieczeństwo - Android

- skrypt operuje wyłącznie na poziomie użytkownika (`--user 0`) — nie wymaga roota
- przed zmianami tworzony jest backup listy wszystkich pakietów
- biała lista pakietów systemowych krytycznych dla działania Androida — nie można ich przypadkowo usunąć
- tryb `--dry-run` — podgląd operacji bez wykonania

## Ważne ograniczenia - Android

- niektóre pakiety producenta są zabezpieczone i nie można ich usunąć nawet przez ADB — skrypt zgłosi błąd i przejdzie dalej
- lista pakietów w `packages.json` jest ogólna — nazwy pakietów różnią się między producentami (np. Samsung vs Xiaomi)
- operacje przez Wi-Fi ADB wymagają wcześniejszego sparowania przez USB

---

# Windows Debloater

Narzędzie do usuwania zbędnego oprogramowania preinstalowanego przez Microsoft oraz wyłączania funkcji zbierających dane użytkownika — bez ryzyka uszkodzenia systemu.

## Cel projektu - Windows

Windows 10/11 domyślnie instaluje wiele aplikacji i usług, których większość użytkowników nie potrzebuje. Część z nich działa w tle, zużywa zasoby i wysyła dane do Microsoftu. Ten projekt pozwala w bezpieczny sposób pozbyć się tych elementów i odzyskać kontrolę nad własnym systemem.

## Funkcje - Windows

- usuwanie zbędnych aplikacji (Cortana, Xbox Game Bar, Weather, News i inne)
- wyłączanie telemetrii i zbierania danych diagnostycznych
- wyłączanie zbędnych usług systemowych
- backup rejestru przed każdą zmianą (możliwość cofnięcia)
- tryb podglądu (*dry run*) — zobaczysz co zostanie zrobione, zanim to zrobisz
- GUI z listą checkboxów — sam wybierasz co chcesz usunąć
- wbudowana w interfejs konsola logów wypluwająca na żywo zdarzenia procesów
- tryb *Hard Remove* odpinający pakiety z wbudowanego obrazu Windowsa (ProvisionedPackage)

## Wymagania - Windows

- Windows 10 (v1903+) lub Windows 11
- Python 3.10+
- PowerShell 5.1+ (wbudowany w Windows)
- skrypt posiada zintegrowany moduł UAC (samoczynnie prosi o podniesienie uprawnień Administratora przy starcie)

## Instalacja - Windows

```bash
git clone https://github.com/TWOJ_LOGIN/NOtrash.git
cd NOtrash/windows
pip install -r requirements.txt
```

Uruchom aplikację:

```bash
python main.py
```

## Jak działa - Windows

1. GUI wczytuje `config/tasks.json` i wyświetla listę dostępnych operacji z checkboxami.
2. Użytkownik zaznacza co chce wykonać i klika **Uruchom**.
3. Przed jakąkolwiek zmianą w rejestrze skrypt tworzy backup do folderu `backup/`.
4. `engine.py` deleguje zadania do odpowiednich modułów (`apps.py`, `privacy.py`, `services.py`).
5. Każdy moduł wywołuje PowerShell przez `subprocess` i loguje wynik do `logs/`.

## Stos technologiczny - Windows

| Warstwa | Technologia | Rola |
|---|---|---|
| GUI | Python + tkinter | interfejs użytkownika |
| Logika | Python | orchestracja zadań |
| Wykonanie | PowerShell | operacje systemowe |
| Pakiety | PowerShell (Appx) | dynamiczne skanowanie i usuwanie |
| Konfiguracja | JSON | lista zadań |

## Bezpieczeństwo - Windows

- skrypt **nigdy** nie dotyka plików krytycznych dla systemu
- każda operacja na rejestrze poprzedzona jest automatycznym backupem
- tryb `--dry-run` pozwala podejrzeć operacje bez ich wykonania
- białe listy aplikacji i usług systemowych — nie można ich przypadkowo usunąć

## Cofanie zmian - Windows

Backup rejestru zapisywany jest do `backup/` jako plik `.reg`. Aby cofnąć zmiany:

```text
Dwuklik na plik .reg → "Tak" w oknie potwierdzenia
```

Usunięte aplikacje można ponownie zainstalować przez Microsoft Store (UWAGA: Zastosowanie flagi TRWAŁEGO usunięcia pakietu z obrazu dysku dla wszystkich użytkowników całkowicie blokuje możliwość pobrania starych komponentów).

## Licencja

MIT
