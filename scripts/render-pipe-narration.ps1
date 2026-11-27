param([switch]$CustomerCorrections,[switch]$FullRequirements,[switch]$RoundTwo)
$ErrorActionPreference='Stop'
$pipeRoot=Split-Path $PSScriptRoot -Parent
$pipeStoryName=if($RoundTwo){'pipe-round2-story.json'}elseif($FullRequirements){'pipe-full-demo-story.json'}elseif($CustomerCorrections){'pipe-customer-demo-story.json'}else{'pipe-video-story.json'}
$pipeStory=Get-Content -LiteralPath (Join-Path $PSScriptRoot $pipeStoryName) -Raw -Encoding UTF8 | ConvertFrom-Json
$pipeAudioRelative=if($RoundTwo){'.runtime/pipe-erp/video/round-two/audio'}elseif($FullRequirements){'.runtime/pipe-erp/video/full-requirements/audio'}elseif($CustomerCorrections){'.runtime/pipe-erp/video/customer-corrections/audio'}else{'.runtime/pipe-erp/video/audio'}
$pipeAudio=Join-Path $pipeRoot $pipeAudioRelative
New-Item -ItemType Directory -Force -Path $pipeAudio | Out-Null
Add-Type -AssemblyName System.Speech
$pipeVoice=New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
 $pipeVoice.SelectVoice('Microsoft Huihui Desktop');$pipeVoice.Rate=1;$pipeVoice.Volume=100
 $pipeFormat=New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(24000,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
 foreach($pipeChapter in $pipeStory.chapters){
  $pipeIndex=0
  foreach($pipeShot in $pipeChapter.shots){
   $pipeIndex++;$pipeWav=Join-Path $pipeAudio ($pipeChapter.id+'-'+$pipeIndex+'.wav')
   if(Test-Path -LiteralPath $pipeWav){continue}
   $pipeVoice.SetOutputToWaveFile($pipeWav,$pipeFormat);$pipeVoice.Speak($pipeShot.text);$pipeVoice.SetOutputToNull()
  }
  Write-Output ('Narration ready: '+$pipeChapter.id)
 }
}finally{$pipeVoice.Dispose()}
