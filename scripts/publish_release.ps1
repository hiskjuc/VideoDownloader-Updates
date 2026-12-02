# scripts/publish_release.ps1
param (
    [Parameter(Mandatory=$true)][string]$Version,
    [Parameter(Mandatory=$true)][string]$Notes,
    [Parameter(Mandatory=$true)][string]$InstallerPath,
    [Parameter(Mandatory=$true)][string]$CorrespondingSourcePath,
    [Parameter(Mandatory=$true)][string]$TargetCommit,
    [switch]$Publish
)

$ErrorActionPreference = "Stop";

function Invoke-ExternalCommand {
    param ([scriptblock]$Command)
    $oldEAP =$ErrorActionPreference;
    $ErrorActionPreference = "Continue";
    try {
        $output = &$Command;
        $exitCode =$LASTEXITCODE;

        $outStr = "";
        if ($null -ne$output) {
            $outArray = @($output);
            $outStr = [System.String]::Join([System.Environment]::NewLine,$outArray);
        }

        return @{ Output = $outStr; ExitCode =$exitCode };
    } finally {
        $ErrorActionPreference =$oldEAP;
    }
}

if (-not (Get-Command -Name "gh" -ErrorAction SilentlyContinue)) {
    Write-Host "ERRO: GitHub CLI (gh) não encontrado. Instale com: winget install GitHub.cli" -ForegroundColor Red;
    exit 1;
}

$cleanVersion =$Version.Trim();
if ($cleanVersion.StartsWith("v") -or $cleanVersion.StartsWith("V")) {
    $cleanVersion =$cleanVersion.Substring(1).Trim();
}

if ($cleanVersion -notmatch "^\d+\.\d+\.\d+$") {
    Write-Host "ERRO: Versão inválida '$Version'. Use o formato semântico X.Y.Z (ex: 1.1.0)." -ForegroundColor Red;
    exit 1;
}

$tag = "v$cleanVersion";
$cleanTargetCommit = $TargetCommit.Trim().ToLowerInvariant();
if ($cleanTargetCommit -notmatch "^[0-9a-f]{40}$") {
    Write-Host "ERRO: TargetCommit inválido '$TargetCommit'. Informe o SHA completo de 40 caracteres hexadecimais." -ForegroundColor Red;
    exit 1;
}

if ($Publish) {
    Write-Host "--- Preparando publicação PÚBLICA da release $tag (commit $cleanTargetCommit) ---" -ForegroundColor Yellow;
    Write-Host "[MODO PÚBLICO] Parâmetro -Publish informado: a release $tag será publicada PUBLICAMENTE." -ForegroundColor Yellow;
} else {
    Write-Host "--- Preparando criação de RASCUNHO (Draft) da release $tag (commit $cleanTargetCommit) ---" -ForegroundColor Cyan;
    Write-Host "[MODO SEGURO - DRAFT] A release $tag será criada como RASCUNHO (não pública). Use -Publish para publicar publicamente." -ForegroundColor Cyan;
}

# 1. Validar arquivo do instalador
if (-not (Test-Path -LiteralPath "$InstallerPath" -PathType Leaf)) {
    Write-Host "ERRO: O instalador não foi encontrado em: $InstallerPath" -ForegroundColor Red;
    exit 1;
}

$installerItem = Get-Item -LiteralPath "$InstallerPath";
if ($installerItem.Name -cne "VideoDownloader_Setup.exe") {
    Write-Host "ERRO: O arquivo do instalador deve se chamar exatamente 'VideoDownloader_Setup.exe' (recebido: '$($installerItem.Name)')." -ForegroundColor Red;
    exit 1;
}

if ($installerItem.Length -le 0) {
    Write-Host "ERRO: O arquivo VideoDownloader_Setup.exe está vazio." -ForegroundColor Red;
    exit 1;
}

# 1b. Validar pacote obrigatório de Corresponding Source do FFmpeg
if ([string]::IsNullOrWhiteSpace($CorrespondingSourcePath)) {
    Write-Host "ERRO: O parâmetro -CorrespondingSourcePath é obrigatório." -ForegroundColor Red;
    exit 1;
}

if (-not (Test-Path -LiteralPath "$CorrespondingSourcePath" -PathType Leaf)) {
    Write-Host "ERRO: Pacote Corresponding Source não encontrado em: $CorrespondingSourcePath" -ForegroundColor Red;
    exit 1;
}

$sourceItem = Get-Item -LiteralPath "$CorrespondingSourcePath";
$expectedSourceName = "vano-$cleanVersion-ffmpeg-btbn-recipe-and-core-source.zip";
if ($sourceItem.Name -cne $expectedSourceName) {
    Write-Host "ERRO: O pacote Corresponding Source deve se chamar exatamente '$expectedSourceName' (recebido: '$($sourceItem.Name)')." -ForegroundColor Red;
    exit 1;
}

if ($sourceItem.Length -le 0) {
    Write-Host "ERRO: O pacote Corresponding Source está vazio: $($sourceItem.FullName)" -ForegroundColor Red;
    exit 1;
}

# 1c. Validar existência local do commit alvo no repositório Git
$gitCommitCheck = Invoke-ExternalCommand { & git cat-file -t "$cleanTargetCommit" 2>&1 };
if ($gitCommitCheck.ExitCode -ne 0 -or $gitCommitCheck.Output.Trim() -ne "commit") {
    Write-Host "ERRO: O commit alvo '$cleanTargetCommit' não foi encontrado como commit válido no repositório Git local." -ForegroundColor Red;
    exit 1;
}

# 2. Conferir consistência com version.py
if (-not (Test-Path -LiteralPath "version.py" -PathType Leaf)) {
    Write-Host "ERRO: Arquivo version.py não encontrado na raiz do projeto." -ForegroundColor Red;
    exit 1;
}

$versionPyContent = Get-Content -LiteralPath "version.py" -Raw -Encoding UTF8;
if ($versionPyContent -notmatch '__version__\s*=\s*"([^"]+)"') {
    Write-Host "ERRO: Não foi possível ler __version__ em version.py." -ForegroundColor Red;
    exit 1;
}
$pyVersion =$matches[1].Trim();

$cfgOwner = "";
if ($versionPyContent -match 'GITHUB_OWNER\s*=\s*"([^"]*)"') {
    $cfgOwner =$matches[1].Trim();
}

if ([string]::IsNullOrWhiteSpace($cfgOwner) -or$cfgOwner -eq "SEU_USUARIO") {
    Write-Host "ERRO: GITHUB_OWNER não está configurado corretamente em version.py. Valor lido: '$cfgOwner'." -ForegroundColor Red;
    exit 1;
}

$cfgRepo = "VideoDownloader-Updates";
if ($versionPyContent -match 'GITHUB_REPO\s*=\s*"([^"]+)"') {
    $cfgRepo =$matches[1].Trim();
}

if ($pyVersion -ne$cleanVersion) {
    Write-Host "ERRO: Divergência de versão! Parâmetro informado ($cleanVersion) != version.py ($pyVersion)." -ForegroundColor Red;
    exit 1;
}

# 3. Conferir consistência com o arquivo do Inno Setup (.iss)
$issCandidates = @("installer\VideoDownloader.iss", "installer\VideoDownloader_Setup.iss");
$issFile =$null;
$issCandidates | ForEach-Object {
    $candidate =$_;
    if (-not $issFile -and (Test-Path -LiteralPath "$candidate" -PathType Leaf)) {
        $issFile =$candidate;
    }
};

if (-not $issFile) {
    Write-Host "ERRO: Arquivo .iss do instalador não encontrado na pasta installer\." -ForegroundColor Red;
    exit 1;
}

$issContent = Get-Content -LiteralPath "$issFile" -Raw -Encoding UTF8;
if ($issContent -notmatch '(?m)^AppVersion\s*=\s*([^\r\n]+)') {
    Write-Host "ERRO: Diretiva AppVersion não encontrada em $issFile." -ForegroundColor Red;
    exit 1;
}
$issVersion =$matches[1].Trim();

if ($issVersion -ne$cleanVersion) {
    Write-Host "ERRO: Divergência de versão! version.py ($cleanVersion) != $issFile AppVersion ($issVersion)." -ForegroundColor Red;
    exit 1;
}

# 4. Verificar autenticação e repositório no GitHub CLI
$authCheck = Invoke-ExternalCommand { & gh auth status 2>&1 };
if ($authCheck.ExitCode -ne 0) {
    Write-Host "ERRO: GitHub CLI não autenticado. Execute 'gh auth login'." -ForegroundColor Red;
    exit 1;
}

$userCheck = Invoke-ExternalCommand { & gh api user -q ".login" 2>&1 };
if ($userCheck.ExitCode -ne 0 -or [string]::IsNullOrWhiteSpace($userCheck.Output)) {
    Write-Host "ERRO: Não foi possível obter o usuário autenticado no GitHub." -ForegroundColor Red;
    exit 1;
}
$ghUser =$userCheck.Output.Trim();

if ($cfgOwner.ToLowerInvariant() -ne$ghUser.ToLowerInvariant()) {
    Write-Host "ERRO: GITHUB_OWNER configurado em version.py ('$cfgOwner') difere da conta autenticada no gh ('$ghUser')." -ForegroundColor Red;
    exit 1;
}

$fullRepo = "$ghUser/$cfgRepo";
$repoCheck = Invoke-ExternalCommand { & gh api "repos/$fullRepo" 2>&1 };
if ($repoCheck.ExitCode -ne 0) {
    Write-Host "ERRO: O repositório '$fullRepo' não existe ou não está acessível:" -ForegroundColor Red;
    Write-Host $repoCheck.Output -ForegroundColor Red;
    exit 1;
}

$isPrivateCheck = Invoke-ExternalCommand { & gh api "repos/$fullRepo" -q ".private" 2>&1 };
if ($isPrivateCheck.ExitCode -ne 0 -or [string]::IsNullOrWhiteSpace($isPrivateCheck.Output)) {
    Write-Host "ERRO: Não foi possível verificar a visibilidade do repositório '$fullRepo'." -ForegroundColor Red;
    exit 1;
}
$isPrivate =$isPrivateCheck.Output.Trim().ToLowerInvariant();
if ($isPrivate -eq "true") {
    Write-Host "ERRO: O repositório '$fullRepo' é privado. O atualizador exige um repositório público para distribuir atualizações." -ForegroundColor Red;
    exit 1;
} elseif ($isPrivate -ne "false") {
    Write-Host "ERRO: Valor inesperado ao consultar a visibilidade do repositório: '$isPrivate'." -ForegroundColor Red;
    exit 1;
}

# 5. Garantir que a release e a tag ainda não existem (diferenciando 404 de falhas de rede)
$releaseLookup = Invoke-ExternalCommand { & gh api "repos/$fullRepo/releases/tags/$tag" 2>&1 };
if ($releaseLookup.ExitCode -eq 0) {
    Write-Host "ERRO: Já existe uma release publicada para a tag $tag em $fullRepo." -ForegroundColor Red;
    exit 1;
}
if ($releaseLookup.Output -notmatch "(?i)(HTTP 404|Not Found)") {
    Write-Host "ERRO: Falha ao consultar releases existentes em ${fullRepo}:" -ForegroundColor Red;
    Write-Host $releaseLookup.Output -ForegroundColor Red;
    exit 1;
}

$tagLookup = Invoke-ExternalCommand { & gh api "repos/$fullRepo/git/ref/tags/$tag" 2>&1 };
if ($tagLookup.ExitCode -eq 0) {
    Write-Host "ERRO: A tag Git $tag já existe no repositório $fullRepo." -ForegroundColor Red;
    exit 1;
}
if ($tagLookup.Output -notmatch "(?i)(HTTP 404|Not Found)") {
    Write-Host "ERRO: Falha ao verificar tags existentes em ${fullRepo}:" -ForegroundColor Red;
    Write-Host $tagLookup.Output -ForegroundColor Red;
    exit 1;
}

# 5b. Confirmar que o commit alvo existe no repositório remoto antes de criar a release
$remoteCommitLookup = Invoke-ExternalCommand { & gh api "repos/$fullRepo/commits/$cleanTargetCommit" -q ".sha" 2>&1 };
if ($remoteCommitLookup.ExitCode -ne 0 -or $remoteCommitLookup.Output.Trim().ToLowerInvariant() -ne $cleanTargetCommit) {
    Write-Host "ERRO: O commit alvo '$cleanTargetCommit' não existe no repositório remoto '$fullRepo'. Faça push do commit antes de executar este script." -ForegroundColor Red;
    if (-not [string]::IsNullOrWhiteSpace($remoteCommitLookup.Output)) {
        Write-Host $remoteCommitLookup.Output -ForegroundColor Red;
    }
    exit 1;
}

# 6. Preparar notas da release e manifesto SHA-256 em diretórios temporários exclusivos
$baseTempPath = ([System.IO.Path]::GetTempPath());
$notesRandomId = ([System.Guid]::NewGuid().ToString("N"));
$checksumRandomId = ([System.Guid]::NewGuid().ToString("N"));

$notesFileName = "vd_notes_" + $notesRandomId + ".md";
$checksumFolderName = "vd_checksum_" + $checksumRandomId;

$notesTempFile = Join-Path -Path "$baseTempPath" -ChildPath "$notesFileName";
$checksumTempDir = Join-Path -Path "$baseTempPath" -ChildPath "$checksumFolderName";
New-Item -ItemType Directory -Path "$checksumTempDir" -Force | Out-Null;
$checksumFile = Join-Path -Path "$checksumTempDir" -ChildPath "checksums.txt";

try {
    if (Test-Path -LiteralPath "$Notes" -PathType Leaf) {
        $notesText = Get-Content -LiteralPath "$Notes" -Raw -Encoding UTF8;
    } else {
        $notesText = $Notes;
    }

    if ([string]::IsNullOrWhiteSpace($notesText)) {
        Write-Host "ERRO: As notas da release não podem estar vazias." -ForegroundColor Red;
        exit 1;
    }

    $utf8NoBom = [System.Text.UTF8Encoding]::new($false);
    [System.IO.File]::WriteAllText($notesTempFile, $notesText, $utf8NoBom);

    # 7. Calcular SHA-256 dos dois assets obrigatórios e gerar checksums.txt em UTF-8 sem BOM (nomes planos)
    $hash = (Get-FileHash -LiteralPath "$($installerItem.FullName)" -Algorithm SHA256).Hash.ToLowerInvariant();
    $sourceHash = (Get-FileHash -LiteralPath "$($sourceItem.FullName)" -Algorithm SHA256).Hash.ToLowerInvariant();
    Write-Host "SHA-256 $($installerItem.Name): $hash" -ForegroundColor Gray;
    Write-Host "SHA-256 $($sourceItem.Name): $sourceHash" -ForegroundColor Gray;

    $checksumLines = @(
        "$hash  $($installerItem.Name)",
        "$sourceHash  $($sourceItem.Name)"
    );
    $checksumContent = ([System.String]::Join("`n", $checksumLines)) + "`n";
    [System.IO.File]::WriteAllText($checksumFile, $checksumContent, $utf8NoBom);

    $releaseAssets = @($installerItem.FullName, $sourceItem.FullName, $checksumFile);
    $ghReleaseArgs = @(
        "release", "create", "$tag"
    ) + $releaseAssets + @(
        "--repo", "$fullRepo",
        "--target", "$cleanTargetCommit",
        "--title", "VANO $tag",
        "--notes-file", "$notesTempFile"
    );

    if (-not $Publish) {
        $ghReleaseArgs += "--draft";
        Write-Host "Criando RASCUNHO (Draft) da release $tag em $fullRepo (target: $cleanTargetCommit)..." -ForegroundColor Cyan;
    } else {
        Write-Host "Publicando release PÚBLICA $tag em $fullRepo (target: $cleanTargetCommit)..." -ForegroundColor Yellow;
    }

    $releaseCreate = Invoke-ExternalCommand { & gh @ghReleaseArgs 2>&1 };
    if ($releaseCreate.ExitCode -ne 0) {
        Write-Host "ERRO: O comando 'gh release create' falhou:`n$($releaseCreate.Output)" -ForegroundColor Red;
        exit 1;
    }

    $releaseUrlCheck = Invoke-ExternalCommand { & gh release view "$tag" --repo "$fullRepo" --json url -q ".url" 2>&1 };
    if ($releaseUrlCheck.ExitCode -ne 0 -or [string]::IsNullOrWhiteSpace($releaseUrlCheck.Output)) {
        Write-Host "AVISO: A release foi criada com sucesso, mas a API falhou ao recuperar o link de confirmação." -ForegroundColor Yellow;
        Write-Host "Por favor, verifique manualmente no GitHub se a release '$tag' está visível." -ForegroundColor Yellow;
    } else {
        $releaseUrl =$releaseUrlCheck.Output.Trim();
        if (-not $Publish) {
            Write-Host "Rascunho (Draft) criado e verificado com sucesso! Revise no GitHub antes de publicar." -ForegroundColor Green;
        } else {
            Write-Host "Release pública criada e verificada com sucesso!" -ForegroundColor Green;
        }
        Write-Host "URL: $releaseUrl" -ForegroundColor Green;
    }
}
finally {
    if (Test-Path -LiteralPath "$notesTempFile") {
        Remove-Item -LiteralPath "$notesTempFile" -Force -ErrorAction SilentlyContinue;
    }
    if (Test-Path -LiteralPath "$checksumTempDir") {
        Remove-Item -LiteralPath "$checksumTempDir" -Recurse -Force -ErrorAction SilentlyContinue;
    }
}