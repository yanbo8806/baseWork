$ErrorActionPreference='Stop'
$pipeTaskRoot=Split-Path $PSScriptRoot -Parent
$pipeStory=Get-Content -LiteralPath (Join-Path $pipeTaskRoot 'scripts/pipe-assistant-demo-story.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$pipeAudio=Join-Path $pipeTaskRoot '.runtime/pipe-erp/assistant/demo/audio'
New-Item -ItemType Directory -Force -Path $pipeAudio | Out-Null
Add-Type -AssemblyName System.Speech
$pipeVoice=New-Object System.Speech.Synthesis.SpeechSynthesizer
try{
 $pipeVoice.SelectVoice('Microsoft Huihui Desktop');$pipeVoice.Rate=1;$pipeVoice.Volume=100
 $pipeFormat=New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(24000,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
 foreach($pipeChapter in $pipeStory.chapters){foreach($pipeShot in $pipeChapter.shots){$pipeWav=Join-Path $pipeAudio ($pipeShot.id+'.wav');if(Test-Path -LiteralPath $pipeWav){continue};$pipeVoice.SetOutputToWaveFile($pipeWav,$pipeFormat);$pipeVoice.Speak($pipeShot.text);$pipeVoice.SetOutputToNull()};Write-Output ('Narration ready: '+$pipeChapter.id)}
}finally{$pipeVoice.Dispose()}
