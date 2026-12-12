# TextDinVideo

**Extract the spoken and on-screen text from any video — locally, on your own computer — and translate it offline.**

🇷🇴 **[Citește în limba română ↓](#romana)**

---

<a id="english"></a>

## 🇬🇧 English

### What problem does it solve?

You have a video (a tutorial, an interview, a lecture, a recording from YouTube or Vimeo) and you need its text: subtitles to burn in or upload, a transcript to read or search, or a translation into another language. Online services cost money, have upload limits and send your footage to someone else's servers.

**TextDinVideo** does all of this **100% locally on Windows**, using your NVIDIA GPU when one is available:

- it turns **speech into subtitles** in the language actually spoken in the video;
- it reads the **text shown on screen** (titles, slides, burned-in subtitles) with OCR;
- it **translates** the result offline, without sending anything to the internet;
- it exports ready-to-use **.srt / .vtt / .txt / .json** files.

### Main features

- **Three extraction modes**, chosen before processing:
  - **Audio only** (speech → subtitles), with `faster-whisper` (models `tiny` → `large-v3`);
  - **On-screen text only** (OCR), with **EasyOCR** (Romanian diacritics, 80+ languages) or **RapidOCR** (fast, ONNX);
  - **Both** combined, sorted on one timeline.
- **Original language preserved:** speech is transcribed, never force-translated to English. The language can be detected automatically or chosen explicitly.
- **GPU acceleration (NVIDIA CUDA)** for both transcription and OCR, with an automatic fallback to the CPU.
- **Videos from links:** paste a YouTube, Vimeo or other platform link (anything supported by `yt-dlp`); the video is downloaded (up to 1080p) to `Videos\TextDinVideo` and processed automatically. For sites that require an account (e.g. Vimeo), the app can use the login session of your browser (Firefox, Edge, Chrome, Brave, Opera).
- **Offline translation** with **Argos Translate** (language packs are downloaded once, then everything runs offline), or with a **local LLM through Ollama**. You can translate automatically right after extraction, or later on the already extracted text, without processing the video again.
- **Built-in editor:** an editable table (Start, End, Source AUDIO/OCR, Original text, Translation), continuous-text tabs and a processing log.
- **Export** to `.srt`, `.vtt`, `.txt`, `.json` in *Original*, *Translated* or *Bilingual* variants.
- **OCR tuning:** scan interval, screen region (full screen / bottom subtitle area / top area), static-frame skipping and duplicate removal.
- **Drag & drop** for video files and for links dragged from the browser.

### Requirements

| Component | Details |
|---|---|
| Operating system | Windows 10 / 11, 64-bit |
| Python | 3.11 (only when running from source) |
| FFmpeg | `ffmpeg` and `ffprobe` in `PATH` (only when running from source; the executable includes them) |
| GPU *(optional, recommended)* | NVIDIA card with a recent driver supporting CUDA 12 / 13; without it, everything runs on the CPU (much slower for OCR) |
| Disk space | ~6 GB for the executable folder, plus the models downloaded on first use (Whisper `large-v3` ≈ 3 GB, `medium` ≈ 1.5 GB, `small` ≈ 0.5 GB; EasyOCR ≈ 100 MB; ≈ 100 MB per Argos language pair) |
| Internet | Only for downloading models the first time and for videos from links; processing itself is offline |
| Ollama *(optional)* | Installed and running locally, if you want LLM-based translation |

### Installation

#### Option A — Ready-made executable

Copy the whole `dist\TextDinVideo` folder anywhere and run **`TextDinVideo.exe`**. Python and FFmpeg are not needed. Keep the folder together: the `.exe` needs the `_internal` folder next to it.

#### Option B — From source

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt
```

For **OCR on the GPU**, also install the CUDA build of PyTorch:

```powershell
.\.venv\Scripts\pip.exe install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu130
```

Start the application by double-clicking **`run.bat`**, or:

```powershell
.\.venv\Scripts\python.exe -m src.main
```

#### Building the executable yourself

```powershell
.\build_exe.ps1
```

The result is `dist\TextDinVideo\TextDinVideo.exe` (with the application icon from `assets\app.ico`). It bundles FFmpeg, the NVIDIA libraries and PyTorch CUDA.

### How to use it

The interface is in Romanian; the button names are given below as they appear on screen, with their meaning in brackets.

1. **Choose the video**
   - press **Alege Video...** (*Choose video*) or drag a file into the window; **or**
   - paste a link in the **Link** field (YouTube, Vimeo…). For sites that require an account, pick the browser you are already logged in with under **Cont din browser** (*Account from browser*).
2. **Set the options** (left panel):
   - **Mod extragere** (*Extraction mode*): Ambele (*Both*) / Doar Audio (*Audio only*) / Doar Text Vizual (*On-screen text only*);
   - **Limba video** (*Video language*): automatic detection or a specific language;
   - **Model Whisper**: `small` is fast, `large-v3` is the most accurate; **Dispozitiv** (*Device*): Auto (GPU if available);
   - **Optiuni Text Vizual (OCR)**: engine, scan interval, screen region;
   - **Optiuni Traducere** (*Translation*): tick **Tradu automat imediat dupa extragere** (*Translate automatically after extraction*) and choose the target language and engine (Argos offline or Ollama).
3. Press **Porneste Extragerea** (*Start extraction*). Progress is shown in the bar and in the **Jurnal (Log)** tab. For a link, the video is downloaded first, then processed.
4. **Review and correct** the text directly in the table.
5. *(Optional)* translate the already extracted text into another language with **Tradu textul extras** (*Translate extracted text*).
6. **Export** with **Export .SRT / .VTT / .TXT** (Original / Tradus = *Translated* / Bilingv = *Bilingual*), or **Copiaza Text** (*Copy text*) to the clipboard.

**Tips**
- For screen recordings of software (tutorials), OCR reads every menu and produces noise: use **Doar Audio** (*Audio only*).
- For burned-in subtitles, set the OCR region to **Zona subtitrari (jos 35%)** (*Subtitle area, bottom 35%*).
- The first run of a new model or language pair downloads it once; after that it works offline.

**Diagnostics:** `TextDinVideo.exe --selftest <video_or_link> <report.txt>` runs the whole chain (download, transcription, OCR, translation) without the interface and writes which device was used and the result.

**Automated tests (from source):**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### License

Copyright © 2026 **Ionita George Razvan**

This project is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)** — see the [LICENSE](LICENSE) file for the full text.

In short: you may use, study, modify and share this software, but **any derivative work — including any modified version offered to users over a network, such as a web service or SaaS built on this code — must also be released as open source under the same AGPL-3.0 license**, with its complete source code made available to its users.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. Third-party components (FFmpeg, PyTorch, faster-whisper, EasyOCR, yt-dlp, Argos Translate, Qt / PySide6, etc.) remain under their own licenses.

<p align="right"><a href="#english">↑ Back to top</a></p>

---

<a id="romana"></a>

## 🇷🇴 Română

🇬🇧 **[Read in English ↑](#english)**

### Ce problemă rezolvă?

Ai un videoclip (un tutorial, un interviu, un curs, o înregistrare de pe YouTube sau Vimeo) și ai nevoie de textul lui: subtitrări pe care să le pui în video sau să le încarci, o transcriere pe care s-o citești sau în care să cauți, ori o traducere în altă limbă. Serviciile online costă bani, au limite la încărcare și îți trimit materialele pe serverele altcuiva.

**TextDinVideo** face toate acestea **100% local, pe Windows**, folosind placa video NVIDIA când există:

- transformă **vorbirea în subtitrări**, în limba în care se vorbește efectiv în video;
- citește **textul afișat pe ecran** (titluri, slide-uri, subtitrări arse în imagine) cu OCR;
- **traduce** rezultatul offline, fără să trimită nimic pe internet;
- exportă fișiere gata de folosit: **.srt / .vtt / .txt / .json**.

### Funcționalități principale

- **Trei moduri de extragere**, alese înainte de procesare:
  - **Doar audio** (vorbire → subtitrări), cu `faster-whisper` (modele `tiny` → `large-v3`);
  - **Doar text de pe ecran** (OCR), cu **EasyOCR** (diacritice românești, peste 80 de limbi) sau **RapidOCR** (rapid, ONNX);
  - **Ambele** combinate, ordonate pe aceeași linie de timp.
- **Limba originală păstrată:** vorbirea este transcrisă, niciodată tradusă forțat în engleză. Limba poate fi detectată automat sau aleasă explicit.
- **Accelerare pe placa video (NVIDIA CUDA)** atât pentru transcriere, cât și pentru OCR, cu trecere automată pe procesor dacă placa nu e disponibilă.
- **Videoclipuri din link-uri:** lipești un link de YouTube, Vimeo sau altă platformă (orice suportă `yt-dlp`); videoclipul se descarcă (maxim 1080p) în `Videos\TextDinVideo` și se procesează automat. Pentru site-urile care cer cont (de ex. Vimeo), aplicația poate folosi sesiunea de autentificare din browserul tău (Firefox, Edge, Chrome, Brave, Opera).
- **Traducere offline** cu **Argos Translate** (pachetele de limbă se descarcă o singură dată, apoi totul merge offline) sau cu un **LLM local prin Ollama**. Poți traduce automat imediat după extragere sau ulterior, pe textul deja extras, fără să reprocesezi videoclipul.
- **Editor integrat:** tabel editabil (Start, End, Sursă AUDIO/OCR, Text original, Traducere), tab-uri cu textul continuu și jurnalul procesării.
- **Export** în `.srt`, `.vtt`, `.txt`, `.json`, în variantele *Original*, *Tradus* sau *Bilingv*.
- **Reglaje OCR:** intervalul de scanare, zona din imagine (tot ecranul / zona subtitrărilor de jos / partea de sus), sărirea cadrelor statice și eliminarea textului repetat.
- **Drag & drop** pentru fișiere video și pentru link-uri trase din browser.

### Cerințe

| Componentă | Detalii |
|---|---|
| Sistem de operare | Windows 10 / 11, 64-bit |
| Python | 3.11 (doar la rularea din cod sursă) |
| FFmpeg | `ffmpeg` și `ffprobe` în `PATH` (doar la rularea din cod sursă; executabilul le include) |
| Placă video *(opțional, recomandat)* | NVIDIA cu driver recent care suportă CUDA 12 / 13; fără ea, totul merge pe procesor (mult mai lent la OCR) |
| Spațiu pe disc | ~6 GB pentru folderul executabilului, plus modelele descărcate la prima folosire (Whisper `large-v3` ≈ 3 GB, `medium` ≈ 1,5 GB, `small` ≈ 0,5 GB; EasyOCR ≈ 100 MB; ≈ 100 MB pentru fiecare pereche de limbi Argos) |
| Internet | Doar pentru descărcarea modelelor prima dată și pentru videoclipurile din link-uri; procesarea în sine e offline |
| Ollama *(opțional)* | Instalat și pornit local, dacă vrei traducere cu un LLM |

### Instalare

#### Varianta A — Executabilul gata făcut

Copiază întregul folder `dist\TextDinVideo` oriunde vrei și pornește **`TextDinVideo.exe`**. Nu ai nevoie de Python sau FFmpeg. Păstrează folderul întreg: `.exe`-ul are nevoie de folderul `_internal` de lângă el.

#### Varianta B — Din cod sursă

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt
```

Pentru **OCR pe placa video**, instalează și varianta CUDA a PyTorch:

```powershell
.\.venv\Scripts\pip.exe install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu130
```

Pornește aplicația cu dublu-click pe **`run.bat`**, sau:

```powershell
.\.venv\Scripts\python.exe -m src.main
```

#### Construirea executabilului

```powershell
.\build_exe.ps1
```

Rezultatul este `dist\TextDinVideo\TextDinVideo.exe` (cu iconița aplicației din `assets\app.ico`). Include FFmpeg, bibliotecile NVIDIA și PyTorch CUDA.

### Cum se folosește

1. **Alege videoclipul**
   - apasă **Alege Video...** sau trage un fișier în fereastră; **sau**
   - lipește un link în câmpul **Link** (YouTube, Vimeo...). Pentru site-urile care cer cont, alege la **Cont din browser** browserul în care ești deja logat.
2. **Setează opțiunile** (panoul din stânga):
   - *Mod extragere*: Ambele / Doar Audio / Doar Text Vizual;
   - *Limba video*: detectare automată sau o limbă anume;
   - *Model Whisper*: `small` e rapid, `large-v3` e cel mai precis; *Dispozitiv*: Auto (placa video, dacă există);
   - *OCR*: motorul, intervalul de scanare, zona din imagine;
   - *Traducere*: bifează **Tradu automat imediat după extragere** și alege limba țintă și motorul (Argos offline sau Ollama).
3. Apasă **Pornește Extragerea**. Progresul apare în bară și în tab-ul **Jurnal (Log)**. La un link, videoclipul se descarcă întâi, apoi se procesează.
4. **Verifică și corectează** textul direct în tabel.
5. *(Opțional)* tradu textul deja extras în altă limbă cu **Tradu textul extras**.
6. **Exportă** în `.srt`, `.vtt` sau `.txt` (Original / Tradus / Bilingv) sau copiază textul în clipboard.

**Sfaturi**
- La înregistrări de ecran cu programe (tutoriale), OCR-ul citește toate meniurile și iese text fără sens: alege **Doar Audio**.
- Pentru subtitrări arse în imagine, pune zona OCR pe **Zona subtitrări (jos 35%)**.
- Prima folosire a unui model sau a unei perechi de limbi îl descarcă o singură dată; după aceea totul merge offline.

**Diagnostic:** `TextDinVideo.exe --selftest <video_sau_link> <raport.txt>` rulează tot lanțul (descărcare, transcriere, OCR, traducere) fără interfață și scrie în raport ce dispozitiv s-a folosit și rezultatul.

**Teste automate (din cod sursă):**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### Licență

Copyright © 2026 **Ionita George Razvan**

Acest proiect este licențiat sub **GNU Affero General Public License v3.0 (AGPL-3.0)**. Textul integral se află în fișierul [LICENSE](LICENSE).

Pe scurt: poți folosi, studia, modifica și distribui acest program, dar **orice produs derivat — inclusiv orice versiune modificată oferită utilizatorilor prin rețea, cum ar fi un serviciu web sau SaaS construit pe acest cod — trebuie să rămână open-source sub aceeași licență AGPL-3.0**, cu codul sursă complet pus la dispoziția utilizatorilor săi.

Acest program este distribuit în speranța că va fi util, dar FĂRĂ NICIO GARANȚIE; nici măcar garanția implicită de VANDABILITATE sau POTRIVIRE PENTRU UN ANUMIT SCOP. Componentele terțe (FFmpeg, PyTorch, faster-whisper, EasyOCR, yt-dlp, Argos Translate, Qt / PySide6 etc.) rămân sub propriile lor licențe.

<p align="right"><a href="#romana">↑ Înapoi sus</a></p>
