$ErrorActionPreference='Stop'
$videoRoot=Split-Path $PSScriptRoot -Parent
$videoStory=Get-Content -LiteralPath (Join-Path $videoRoot 'scripts/appliance-video-story.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$videoAudio=Join-Path $videoRoot '.runtime/appliance/video-20261126/audio'
New-Item -ItemType Directory -Force -Path $videoAudio | Out-Null
Add-Type -AssemblyName System.Speech
$videoSpeech=New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
 $videoSpeech.SelectVoice('Microsoft Huihui Desktop');$videoSpeech.Rate=0;$videoSpeech.Volume=100
 $videoFormat=New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(24000,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
 foreach($chapter in $videoStory.chapters){$path=Join-Path $videoAudio ($chapter.id+'.wav');$videoSpeech.SetOutputToWaveFile($path,$videoFormat);$videoSpeech.Speak($chapter.text);$videoSpeech.SetOutputToNull();Write-Output ('Narration ready: '+$chapter.id)}
} finally {$videoSpeech.Dispose()}
