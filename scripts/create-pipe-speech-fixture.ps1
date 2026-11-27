$ErrorActionPreference='Stop'
$pipeTaskRoot=Split-Path $PSScriptRoot -Parent
$pipeWav=Join-Path $pipeTaskRoot '.runtime/pipe-erp/visit-synthetic.wav'
Add-Type -AssemblyName System.Speech
$pipeVoice=New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $pipeVoice.SelectVoice('Microsoft Huihui Desktop')
    $pipeFormat=New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
    $pipeVoice.SetOutputToWaveFile($pipeWav,$pipeFormat)
    $pipeVoice.Speak('今天拜访客户，客户需要一批塑料管材。明天发送报价，下周安排样品。')
} finally { $pipeVoice.Dispose() }
Write-Output 'Synthetic Mandarin speech fixture created for local ASR verification; not a client recording.'
