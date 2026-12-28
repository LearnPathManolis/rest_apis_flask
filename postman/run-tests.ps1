# Runs the Postman tests with the first key in SECRET_KEY that the app accepts.
# SECRET_KEY can hold one key or several: OLD_KEY,NEW_KEY
param([string]$BaseUrl = "http://127.0.0.1:5000/api/v1")

$keys = @("$env:SECRET_KEY".Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ })
if (-not $keys) {
    Write-Host "SECRET_KEY is empty. Run this through doppler."
    exit 1
}

$workingKey = $null
for ($i = 0; $i -lt $keys.Count; $i++) {
    # this user doesn't exist: 401 means a bad key, 404 means the key was accepted
    try {
        $response = Invoke-WebRequest "$BaseUrl/users/999999" -Headers @{ "X-API-Key" = $keys[$i] } -UseBasicParsing -TimeoutSec 10
        $status = [int]$response.StatusCode
    } catch {
        if (-not $_.Exception.Response) {
            Write-Host "Can't reach the app at $BaseUrl. Start it first."
            exit 1
        }
        $status = [int]$_.Exception.Response.StatusCode
    }

    if ($status -eq 200 -or $status -eq 404) {
        Write-Host "Key $($i + 1) of $($keys.Count) works, using it."
        $workingKey = $keys[$i]
        break
    }
    Write-Host "Key $($i + 1) of $($keys.Count) failed (status $status)."
}

if (-not $workingKey) {
    Write-Host "None of the keys work."
    exit 1
}

postman collection run "$PSScriptRoot/collections/python rest apis" --env-var "api_key=$workingKey" --env-var "base_url=$BaseUrl"
exit $LASTEXITCODE
