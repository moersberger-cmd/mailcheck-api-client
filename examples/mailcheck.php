<?php
declare(strict_types=1);

/**
 * Minimal PHP example for https://mailcheck.moersbergerit.de/api/v1/pruefen
 */
function mailcheck_verify(string $email, ?string $apiKey = null): array {
    $ch = curl_init('https://mailcheck.moersbergerit.de/api/v1/pruefen');
    $headers = ['Content-Type: application/json', 'Accept: application/json'];
    if ($apiKey !== null && $apiKey !== '') {
        $headers[] = 'X-API-Key: ' . $apiKey;
    }
    curl_setopt_array($ch, [
        CURLOPT_POST => true,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 8,
        CURLOPT_HTTPHEADER => $headers,
        CURLOPT_POSTFIELDS => json_encode(['email' => trim($email)], JSON_THROW_ON_ERROR),
    ]);
    $raw = curl_exec($ch);
    $code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    if ($raw === false || $code >= 400) {
        throw new RuntimeException('MailCheck request failed (HTTP ' . $code . ')');
    }
    return json_decode($raw, true, 512, JSON_THROW_ON_ERROR);
}
