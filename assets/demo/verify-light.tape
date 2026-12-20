# Verification without any download: the integrity seal, the research trail and the numbers of the article.
# Recorded with charmbracelet/vhs from the repository root: vhs assets/demo/verify-light.tape
# The chain hash on screen is the one of the version that was sealed; re-record after any new seal.
Output assets/demo/verify-light.gif
Set Shell "bash"
Set FontSize 16
Set Width 1460
Set Height 280
Set Padding 24
Set Theme "Builtin Light"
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
