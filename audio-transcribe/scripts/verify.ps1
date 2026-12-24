function Assert-SpeechResult($transcript, $ExpectedLanguage, $Duration, $Keyword1, $Keyword2) {
    if ($transcript.language -ne $ExpectedLanguage -or !$transcript.duration -or
        [Math]::Abs($transcript.duration - $Duration) -gt 0.5 -or !$transcript.segments.Count) {
        throw 'Unexpected language, duration or empty transcript'
    }
    $last = 0
    foreach ($part in $transcript.segments) {
        if ($null -eq $part.start -or $part.start -lt $last -or $part.end -le $part.start -or
            $part.end -gt $Duration + 0.5) { throw 'Invalid segment times' }
        $last = $part.end
    }
    $words = ($transcript.segments.text -join ' ').Normalize() -replace '\s+', ' '
    foreach ($word in $Keyword1,$Keyword2) {
        if ($words -notmatch [regex]::Escape($word.Trim().Normalize())) { throw 'Missing expected keyword' }
    }
}
