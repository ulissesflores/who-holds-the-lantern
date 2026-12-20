# Verification without any download: the integrity seal, the research trail and the numbers of the article.
# Recorded with charmbracelet/vhs from the repository root: vhs assets/demo/verify-dark.tape
# The chain hash on screen is the one of the version that was sealed; re-record after any new seal.
Output assets/demo/verify-dark.gif
Set Shell "bash"
Set FontSize 16
Set Width 1460
Set Height 280
Set Padding 24
Set Theme { "name": "repo-dark", "background": "#0d1117", "foreground": "#e6edf3", "cursor": "#e6edf3", "selection": "#30363d", "black": "#484f58", "red": "#ff7b72", "green": "#3fb950", "yellow": "#d29922", "blue": "#58a6ff", "magenta": "#bc8cff", "cyan": "#39c5cf", "white": "#b1bac4", "brightBlack": "#6e7681", "brightRed": "#ffa198", "brightGreen": "#56d364", "brightYellow": "#e3b341", "brightBlue": "#79c0ff", "brightMagenta": "#d2a8ff", "brightCyan": "#56d4dd", "brightWhite": "#f0f6fc" }
Set TypingSpeed 35ms
Env PS1 "$ "
Env PYTHONDONTWRITEBYTECODE "1"
Hide
Type "alias python=python3 && clear" Enter
Show
Type "# Seal, research trail and the article's numbers, offline" Enter
Sleep 600ms
Type "python make_provenance.py --verify" Enter
Sleep 3s
Type "python verify_trail.py | tail -n 1" Enter
Sleep 3s
Type "python verify_paper_numbers.py | tail -n 1" Enter
Sleep 4s
