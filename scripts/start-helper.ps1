# Starts the Stream2Heart local dubbing helper. First run installs it and downloads the models.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $root '.venv'
$python = Join-Path $venv 'Scripts\python.exe'

if (-not (Test-Path $python)) {
    py -3.12 -m venv $venv
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is required: https://www.python.org/downloads/' }
    & $python -m pip install --upgrade pip
}

# An older .venv may lack the helper's packages.
& $python -c "import importlib.util as u, sys; sys.exit(not all(map(u.find_spec, ['faster_whisper', 'kokoro_onnx', 'misaki', 'spacy', 'num2words', 'sentencepiece', 'avorythm'])))"
if ($LASTEXITCODE -ne 0) {
    & $python -m pip install -e "$root[local]"
    if ($LASTEXITCODE -ne 0) { throw 'Install failed.' }
}

& $python -m avorythm.local_dub @args
