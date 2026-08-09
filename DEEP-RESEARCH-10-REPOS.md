# Deep Research Lanjutan: 10 Repo Vibe Coding

**Tanggal snapshot:** 2026-08-09 (Asia/Jakarta)
**Sumber daftar:** [KDnuggets — 10 GitHub Repositories to Master Vibe Coding](https://www.kdnuggets.com/10-github-repositories-to-master-vibe-coding)

## Kesimpulan singkat

Sepuluh repo tersebut bukan satu kategori yang sama. Artikel mencampur metode/template, katalog discovery, generator aturan, guardrail MCP, orkestrator, dan sandbox execution.

Untuk Codex App, keputusan saya:

- **Adopsi langsung sebagai proses utama:** pola kerja [KhazP/vibe-coding-prompt-template](https://github.com/KhazP/vibe-coding-prompt-template), karena sudah menyediakan AGENTS.md, skill Codex, PRD, TechDesign, research, build, dan review.
- **Adaptasi selektif:** pola PRP/context engineering dari [coleam00/context-engineering-intro](https://github.com/coleam00/context-engineering-intro), tetapi diterjemahkan menjadi dokumen dan skill Codex; jangan menyalin konfigurasi Claude secara mentah.
- **Referensi saja:** kedua daftar awesome-vibe-coding dan [AI-Coding-Style-Guides](https://github.com/lidangzzz/AI-Coding-Style-Guides).
- **Jangan dipasang sebagai default:** [rulebook-ai](https://github.com/botingw/rulebook-ai), [claude-code-settings](https://github.com/feiskyer/claude-code-settings), [vibe-check-mcp-server](https://github.com/PV-Bhat/vibe-check-mcp-server), dan [vibekit](https://github.com/superagent-ai/vibekit).
- **Jangan diadopsi sebagai produk aktif:** [Vibe Kanban](https://github.com/BloopAI/vibe-kanban), karena upstream menyatakan proyeknya sedang sunset dan perusahaan di belakangnya ditutup. Pola worktree/review-nya masih berguna sebagai referensi arsitektur. Lihat [pengumuman resmi shutdown](https://www.vibekanban.com/blog/shutdown).

Tidak ada paket baru yang dipasang selama riset ini. Riset bersifat read-only terhadap clone sementara di /tmp, dokumentasi upstream, metadata GitHub, manifest package, dan source code.

## Metode, cakupan, dan batasan

Untuk setiap repo saya memeriksa README, dokumentasi instalasi, struktur file, manifest package, entry point, tanggal commit/release terakhir, instruction loading, agent execution, filesystem/worktree, network, MCP, credential, logging, telemetry, persistence, dan kecocokan dengan Codex App.

Ini bukan penetration test, audit dependency penuh, atau verifikasi semua klaim performa. Saya tidak menjalankan installer/npm package yang tidak diperlukan, tidak memasukkan credential, dan tidak mengeksekusi agent pada repository produksi. Klaim penelitian atau produktivitas dari upstream dicatat sebagai klaim upstream, bukan fakta yang saya validasi.

## Matriks keputusan

| Repo | Kategori | Sinyal maintenance pada snapshot | Security/operational surface | Keputusan |
|---|---|---|---|---|
| coleam00/context-engineering-intro | Template PRP/context engineering | Commit terakhir 2026-03-16; MIT | Claude commands, Bash/WebFetch, dokumen PRP; bukan sandbox | Adaptasi |
| filipecalegario/awesome-vibe-coding | Katalog | Commit terakhir 2026-04-16; CC0 | Markdown/link/vendor claims; tidak ada runtime | Referensi |
| ai-for-developers/awesome-vibe-coding | Katalog | Commit terakhir 2026-07-19; CC0 | Markdown/link/vendor claims; tidak ada runtime | Referensi |
| KhazP/vibe-coding-prompt-template | Workflow + skill/template | v3.0.0, commit 2026-07-18; MIT | Prompt/template; ada security checklist | Adopsi utama |
| botingw/rulebook-ai | Generator aturan lintas-assistant | Commit terakhir 2025-10-03; MIT | Network/clone pack/Playwright/LLM; sync menghapus aturan lama | Jangan pasang default |
| feiskyer/claude-code-settings | Plugin/settings Claude | Commit terakhir 2026-07-27; MIT | Config Claude, MCP npx unpinned, permission/credential | Jangan impor |
| lidangzzz/AI-Coding-Style-Guides | Prompt eksperimen token | Commit terakhir 2025-09-15; Apache-2.0 | Tidak ada runtime/test; readability dan refactor risk | Referensi eksperimen |
| PV-Bhat/vibe-check-mcp-server | MCP planning/guardrail | README maintenance mode; merge maintenance 2026-07-25 | External LLM, API keys, history di home, HTTP tanpa auth | Eksperimen terisolasi |
| BloopAI/vibe-kanban | Kanban/worktree/agent orchestrator | v0.1.44, commit 2026-04-24; sunset | Binary download, agent process, remote/SSH, telemetry, cleanup | Jangan adopsi |
| superagent-ai/vibekit | CLI/SDK sandbox + observability | Source terakhir 2025-11-10; npm package berhenti 2025 | Docker mount, direct fallback, auto-edit, secrets/log/proxy | Jangan pasang global |

## Temuan per repo

### 1. coleam00/context-engineering-intro

Repo ini adalah template proses Claude Code berbasis PRP (Product/Project Requirement Prompt). Alurnya: edit CLAUDE.md dan contoh, tulis INITIAL.md, jalankan generate PRP, lalu execute PRP. Perintah generate melakukan codebase analysis, riset dokumentasi eksternal, klarifikasi user, dan menghasilkan blueprint implementasi dengan validation gates. Perintah execute memuat PRP, membuat todo plan, mengimplementasikan, menjalankan validasi, dan mengiterasi.

Strukturnya memiliki .claude/commands/generate-prp.md, .claude/commands/execute-prp.md, CLAUDE.md, INITIAL.md, PRPs/, examples/, dan validation/. validation/README.md menawarkan command validasi untuk lint/type/style/unit/E2E.

Security/quality: .claude/settings.local.json memberi allowlist Bash yang lebar (find, mv, mkdir, pytest, python, dan lainnya) serta WebFetch untuk domain tertentu. Itu masuk akal sebagai template Claude pribadi, tetapi bukan baseline yang aman untuk disalin ke Codex. Klaim “jika validate lulus maka app bekerja” terlalu kuat; passing test tidak membuktikan tidak ada defect, secret leak, atau masalah deployment.

Adaptasi Codex yang tepat:

- CLAUDE.md menjadi AGENTS.md atau skill Codex.
- PRPs/ menjadi docs/specs/ atau docs/research/.
- Validation command menjadi script proyek yang eksplisit dan dapat diaudit.
- Web research tetap diperlakukan sebagai input tidak tepercaya.

**Keputusan: adaptasi konsep PRP/context engineering, bukan instalasi command Claude.**

### 2. filipecalegario/awesome-vibe-coding

Ini katalog Markdown berlisensi CC0, bukan framework yang dapat di-install. Isinya mengelompokkan browser tool, IDE, mobile, plugin, local app, CLI, task management, dokumentasi, komunitas, dan berita. Tidak ada runtime atau dependency yang perlu dipercaya.

Kelebihannya breadth dan discovery. Kekurangannya: status, harga, privacy, security, dan klaim vendor berubah cepat; bintang dan keberadaan di daftar bukan bukti kualitas. Banyak issue terbuka, sehingga link dan status tetap perlu diverifikasi sebelum memilih tool.

**Keputusan: referensi discovery saja.** Jangan memasukkan seluruh daftar menjadi dependency atau plugin Codex.

### 3. ai-for-developers/awesome-vibe-coding

Ini katalog kedua yang di artikel diposisikan sebagai “Vibe Coding Tool List”. Ia juga CC0 dan berupa Markdown, dengan bagian web builder, IDE, plugin, local app, CLI, task management, monitoring/cost tracking, dokumentasi, dan artikel. CONTRIBUTING meminta tool yang fungsional/terpelihara dan direct official link, tetapi repo juga mempunyai bagian sponsorship/advertising; kurasi tetap bukan audit independen.

**Keputusan: referensi discovery saja.** Gunakan untuk menemukan kandidat, lalu audit repository upstream, license, privacy, release cadence, dan install surface secara individual.

### 4. KhazP/vibe-coding-prompt-template

Workflow dokumen/skill ini memakai urutan idea → research → PRD → TechDesign → AGENTS.md → build → review. Repo memiliki AGENTS.md, MEMORY.md, REVIEW-CHECKLIST.md, agent_docs/, template dokumen, dan adapter Codex. Adapter menjelaskan instruction chain dari ~/.codex/AGENTS.md dan turun ke root project. Enam skill vibe-* memecah research, PRD, TechDesign, agents, build, dan workflow.

Kontrak prosesnya jelas: vibe-agents mengharapkan docs/PRD-*.md dan docs/TechDesign-*.md; vibe-research dan vibe-prd menghasilkan artefak dokumen; scripts/validate.py memeriksa struktur; CI memeriksa link dengan lychee. Tidak ada application runtime yang dapat menjalankan code secara diam-diam.

Template AGENTS.md melindungi secrets, infrastructure, migrations, dan third-party integration; ia mendorong plan/approval, test/lint, dependency audit, input validation, auth/rate-limit review. SECURITY.md menyatakan template bukan jaminan generated code aman dan credential MCP harus diperlakukan seperti production. Tetap perlu review karena prompt tidak menggantikan threat model.

**Keputusan: adopsi sebagai workflow utama.** Global skills-nya sudah tersedia di /Users/zainalmacs/.codex/skills; routing project ada di [AGENTS.md](/Users/zainalmacs/Documents/Codex/vibe-coding-workflows-lab/AGENTS.md) dan [WORKFLOW-MATRIX.md](/Users/zainalmacs/Documents/Codex/vibe-coding-workflows-lab/WORKFLOW-MATRIX.md).

### 5. botingw/rulebook-ai

rulebook-ai adalah package Python/CLI yang mengelola packs aturan untuk Cursor, Windsurf, Cline, Roo, Kilo, Warp, GitHub Copilot, Claude Code, Codex CLI (AGENTS.md), Gemini CLI, dan assistant lain. Ia membuat .rulebook-ai/, memory/, tools/, lalu menyinkronkan hasil ke lokasi aturan assistant.

Package membawa Playwright, html5lib, DuckDuckGo search, OpenAI/Anthropic/Google clients, dotenv, grpcio, PyYAML, dan dependency lain. Community pack diambil melalui URL/index lalu di-clone dengan git; ref tidak selalu dipin. Dokumentasi pack mengakui kode community pack belum diaudit dan branch default lebih berisiko.

Risiko kritis terhadap Codex: project_sync lebih dulu menghapus path aturan assistant yang dikonfigurasi, kemudian menghasilkan ulang. Untuk target Codex, ini dapat menghapus AGENTS.md project sebelum menulis versi generated. project_clean juga menghapus aturan generated, .rulebook-ai, memory/, dan tools/. Perilaku ini bertentangan dengan source-of-truth AGENTS.md yang kita gunakan.

**Keputusan: jangan pasang di project Codex nyata.** Jika diperlukan untuk team multi-assistant, uji pada throwaway repository dengan backup, pin commit pack, manifest file yang dilindungi, dan wrapper yang menolak delete/overwrite AGENTS.md.

### 6. feiskyer/claude-code-settings

Ini plugin/marketplace/settings untuk Claude Code: skill, agent, settings, MCP manifest, dan helper update. README menunjuk repo settings Codex terpisah; jadi ini bukan integrasi native Codex App. Skill Codex di dalamnya mendelegasikan ke Codex CLI melalui Bash, bukan membuat Codex App mengadopsi plugin Claude.

settings.json template berisi mode acceptEdits, allow/deny/ask permission, model, dan dummy token/base URL. .mcp.json menjalankan npx chrome-devtools-mcp@latest --no-usage-statistics --autoConnect, yaitu dependency runtime unpinned dan browser-control surface. update-cc-plugins.sh melakukan update marketplace/plugin secara massal. File tersebut tidak boleh menimpa konfigurasi user.

Deny list untuk .env, SSH/AWS/credential/key, ask list untuk sudo/force-push, serta panduan least privilege dan prompt-injection awareness adalah ide yang baik. Namun mode permission, MCP, model, dan env harus disesuaikan dengan Codex policy kita.

**Keputusan: jangan impor root config/plugin ke Codex.** Ambil checklist keamanan dan pola dokumentasinya saja.

### 7. lidangzzz/AI-Coding-Style-Guides

Repo ini berisi prompt TOML bertingkat (level 1–8) untuk mengurangi whitespace/newline, memendekkan nama lokal/non-exported, menghapus komentar, dan memaksimalkan fitur bahasa; export name diminta tetap. Contoh KMP diklaim mengecil hingga sekitar seperempat karakter dan kemudian dapat didecompress oleh LLM.

Hanya ada README, README Mandarin, TOML, dan contoh parser JS; tidak ada package runtime lengkap, benchmark reproducible, test suite, atau bukti bahwa refactor agresif mempertahankan semantics. Mengoptimalkan token dengan mengorbankan readability memperbesar biaya code review, debugging, onboarding, dan audit security.

**Keputusan: referensi eksperimen prompt saja.** Jangan menerapkan level 3–8 ke source production. Gunakan ringkasan context/index atau minifikasi pada build artifact, bukan mengompres source yang dipelihara manusia.

### 8. PV-Bhat/vibe-check-mcp-server

Ini MCP server TypeScript untuk vibe_check, vibe_learn, update_constitution, reset_constitution, dan check_constitution. Ia meminta model eksternal untuk memeriksa goal/plan/progress, menyimpan constitution sementara, dan mempertahankan history/learning log di ~/.vibe-check/.

History menyimpan goal, plan, progress, user prompt, dan output; itu dapat berisi detail proprietary. Tool memanggil provider Gemini/OpenAI/OpenRouter/Anthropic sesuai API key dan config. Quickstart npx -y @pv-bhat/vibe-check-mcp start --stdio memakai latest package bila tidak dipin.

Source memiliki loopback default, host allowlist untuk DNS rebinding, CORS checks, body limit 100 KB, error sanitization, dan test untuk beberapa kontrol tersebut. Namun HTTP mode tidak menyediakan authentication/authorization bawaan; wildcard CORS/allowed-host adalah opsi yang dapat mengurangi proteksi. Remote exposure tidak boleh dilakukan hanya dengan membuka port.

README menyebut maintenance mode dan mempublikasikan klaim upstream tentang peningkatan success serta pengurangan harmful actions. Itu bukan benchmark independen; tool juga dapat mengembalikan fallback questions ketika provider gagal sehingga failure bisa tampak seperti hasil normal.

**Keputusan: bukan default Codex.** Eksperimen hanya di project non-rahasia, pin versi, gunakan stdio lokal, batasi provider/credential, review file ~/.vibe-check, dan jangan gunakan HTTP remote tanpa auth layer.

### 9. BloopAI/vibe-kanban

Vibe Kanban adalah aplikasi Rust/Axum + React/TypeScript + SQLite yang membuat issue Kanban, worktree terisolasi per attempt, agent process, diff/review, dev server preview, PR/merge, serta MCP server. Executor punya adapter Codex, Claude, Gemini, Copilot, Amp, Cursor, OpenCode, dan lainnya.

Security/operational surface:

- npx wrapper mengunduh binary platform dari R2, membaca manifest, memverifikasi SHA-256, mengekstrak binary, lalu menjalankannya. Checksum adalah kontrol integritas yang baik, tetapi tetap mempercayakan release server dan binary upstream.
- Backend dapat spawn agent dan script sebagai process group, mengatur environment, menyimpan log, dan membersihkan worktree secara periodik. Cleanup memang diperlukan, tetapi DISABLE_WORKTREE_CLEANUP menonaktifkannya secara global dan operasi remove-worktree bersifat destruktif terhadap workspace target.
- Local server default bind ke 127.0.0.1; middleware origin memeriksa Origin/Host dan VK_ALLOWED_ORIGINS. Remote deployment default memakai listen 0.0.0.0 dan membutuhkan JWT/OAuth/local auth, TLS/reverse proxy, database secret, dan konfigurasi relay.
- Ada jalur PostHog analytics yang meng-hash identifier perangkat/user/home untuk anonymous user ID ketika telemetry dikonfigurasi, serta integrasi Sentry jika DSN tersedia. Organisasi perlu memutuskan telemetry/PII policy sendiri.

README menyatakan “Vibe Kanban is sunsetting”; pengumuman 10 April 2026 menyebut perusahaan di belakangnya ditutup, workspace lokal tetap dapat berjalan, dan layanan remote bertransisi/dihapus. Memulai deployment baru dari repo ini tidak memiliki prospek maintenance yang sehat.

**Keputusan: jangan adopsi sebagai platform aktif.** Pola yang layak dipelajari hanya worktree per task, diff review, approval, dan executor abstraction.

### 10. superagent-ai/vibekit

VibeKit memiliki CLI dan SDK TypeScript untuk menjalankan Claude/Codex/Gemini/Grok/OpenCode di sandbox lokal atau provider cloud, dengan logging, analytics, redaction proxy, session/worktree, GitHub PR, dan streaming command.

Celah antara klaim dan perilaku source:

- Source CLI default settings mengatur sandbox enabled false; jika sandbox tidak aktif, agent dijalankan langsung di host.
- Jika sandbox diaktifkan tetapi Docker/Podman tidak tersedia atau pembuatan sandbox gagal, SandboxEngine dapat fallback ke direct execution setelah warning. Ini harus dianggap fail-open dari sudut pandang policy.
- Docker sandbox me-mount project root ke /workspace, memakai network bridge, resource limit, dan no-new-privileges; ia juga dapat me-mount ~/.anthropic dan ~/.config/claude. Mount tersebut mengurangi isolasi dan memberi akses credential/config ke container.
- Dokumentasi agent Claude menyetel --dangerously-skip-permissions; dokumentasi Codex menjalankan headless auto-edit dan menyatakan network tersedia. Sandbox bukan pengganti approval/least privilege.
- SDK meneruskan withSecrets ke sandbox. CLI menyimpan command, output, durasi, file snapshot, dan analytics di ~/.vibekit; redaction terutama melalui proxy pattern matching, sehingga tidak menjamin semua secret tertangkap dan tidak melindungi data sebelum/di luar proxy.
- Dependency CLI mencantumkan vibekit-proxy: latest; source SDK memiliki jalur Docker pull/build/push dan default image tag latest. Pinning, registry trust, dan outbound network perlu ditentukan oleh adopter.

Source clone terakhir 2025-11-10. Registry menunjukkan package CLI vibekit berhenti di 0.0.4 (2025-10-01), SDK 0.0.70 (2025-10-14), dan proxy 0.0.2 (2025-08-26). Itu terlalu tua untuk dijadikan security boundary default pada 2026 tanpa fork, patch, dan dependency audit.

**Keputusan: jangan install global atau bungkus Codex App dengan VibeKit.** Jika membutuhkan runner agent terisolasi untuk aplikasi sendiri, ambil konsepnya lalu bangun/maintain fork yang pin semua image/package, fail-closed saat sandbox unavailable, minimalkan mount, batasi network, redaksi sebelum logging, dan tambahkan test security.

## Temuan lintas-repo

### 1. Vibe coding memerlukan pemisahan lifecycle

Workflow dokumen, daftar tool, guardrail MCP, orchestration UI, dan sandbox execution menyelesaikan masalah yang berbeda. Menginstal semua repo sekaligus menambah konflik instruction dan attack surface tanpa otomatis meningkatkan kualitas.

### 2. Instruction chain adalah source code

AGENTS.md, skill, prompt, rule pack, CLAUDE.md, dan MCP constitution menentukan tindakan agent. Instruction dari repository/website/community pack harus diperlakukan sebagai input tidak tepercaya, direview, dan dipin. Generator yang menghapus/menimpa instruction lama harus memiliki backup dan explicit approval.

### 3. npx, network, default branch, dan latest adalah dependency

npx -y, package latest, git clone tanpa commit pin, remote Docker image, dan binary download adalah supply-chain decision. Untuk project nyata, gunakan lockfile, exact version/digest, checksum/signature, allowlist host, dan changelog review.

### 4. Sandbox tidak sama dengan safe-by-default

Container dengan project mount, network bridge, credential mount, auto-edit, atau fallback direct execution hanya mengurangi sebagian risiko. Policy harus fail-closed untuk task berisiko dan memisahkan credential production dari workspace agent.

### 5. Observability dapat menjadi data exfiltration

Log command/output, prompt history, file path, machine identifier, PostHog/Sentry, dan external LLM review dapat membawa source proprietary atau secret. Retention, redaction, opt-in telemetry, dan data residency harus menjadi keputusan eksplisit.

## Stack Codex yang disarankan

Stack yang sudah ada di environment ini lebih tepat daripada memasang sepuluh repo:

1. **Brainstorming:** Superpowers brainstorming untuk dialog dan clarification.
2. **Discovery/research:** skill KhazP vibe-research dengan web/source evidence.
3. **Dokumen keputusan:** vibe-prd lalu vibe-techdesign; simpan di docs/.
4. **Instruksi proyek:** AGENTS.md yang kecil dan dapat diaudit; jangan generated overwrite.
5. **Spec formal:** Spec Kit atau Spec-Driven Develop, pilih salah satu lifecycle utama.
6. **Task/implementation:** vibe-build, Agent Skills planning/incremental implementation, dan task/worktree Codex.
7. **Review/convergence:** review checklist, test/lint/security scan, lalu finishing atau converge.

Aturan praktis: satu task = satu orchestrator utama. Jangan menjalankan Spec Kit, Superpowers full lifecycle, Rulebook sync, dan Vibe Check MCP sekaligus karena masing-masing dapat membuat plan, rules, atau state yang tumpang tindih.

## Rencana eksperimen aman

1. Buat throwaway repository tanpa credential dan tanpa data proprietary.
2. Pin exact commit/package/image; catat hash dan license.
3. Jalankan dengan network off atau allowlist sempit dan backup AGENTS.md.
4. Verifikasi file yang dibaca/ditulis/dihapus, child process, outbound request, log, dan home-directory persistence.
5. Uji fail-closed: sandbox tidak tersedia, provider error, malformed instruction, dan cancellation.
6. Hapus seluruh temp state setelah eksperimen; jangan promosikan menjadi global skill sebelum code review dan policy approval.

## Referensi primer

- [KDnuggets article yang menjadi sumber daftar](https://www.kdnuggets.com/10-github-repositories-to-master-vibe-coding)
- [Context Engineering Intro](https://github.com/coleam00/context-engineering-intro)
- [Awesome Vibe Coding — Filipe Calegario](https://github.com/filipecalegario/awesome-vibe-coding)
- [Awesome Vibe Coding — AI for Developers](https://github.com/ai-for-developers/awesome-vibe-coding)
- [Vibe Coding Prompt Template](https://github.com/KhazP/vibe-coding-prompt-template)
- [Rulebook AI](https://github.com/botingw/rulebook-ai)
- [Claude Code Settings](https://github.com/feiskyer/claude-code-settings)
- [AI Coding Style Guides](https://github.com/lidangzzz/AI-Coding-Style-Guides)
- [Vibe Check MCP Server](https://github.com/PV-Bhat/vibe-check-mcp-server)
- [Vibe Kanban](https://github.com/BloopAI/vibe-kanban)
- [Vibe Kanban shutdown announcement](https://www.vibekanban.com/blog/shutdown)
- [VibeKit](https://github.com/superagent-ai/vibekit)
