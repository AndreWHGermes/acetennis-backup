# ModelService — Download, Error Handling & Validation

This reference covers the production-grade ModelService pattern: streaming download, error handling, progress reporting, and ZIP extraction with clean failure recovery.

## Core pattern

```dart
import "dart:io";
import "dart:async";
import "package:http/http.dart" as http;
import "package:archive/archive.dart";
import "package:path_provider/path_provider.dart";

class ModelService {
  static final ModelService _i = ModelService._();
  factory ModelService() => _i;
  ModelService._();

  String? cachedPath;

  Future<bool> checkModel() async {
    final appDir = await getApplicationDocumentsDirectory();
    final modelDir = Directory("${appDir.path}/model-ru");
    if (!await modelDir.exists()) return false;
    final mdlFile = File("${modelDir.path}/am/final.mdl");
    return await mdlFile.exists();
  }

  Future<String> downloadModel(void Function(double) onProgress) async {
    final appDir = await getApplicationDocumentsDirectory();
    final modelDir = Directory("${appDir.path}/model-ru");
    final zipPath = "${appDir.path}/vosk-model.zip";

    if (!await modelDir.exists()) {
      await modelDir.create(recursive: true);
    }

    // Step 1: Stream download
    final url = Uri.parse("https://yourserver.com/vosk-model.zip");
    final client = http.Client();
    try {
      final request = http.Request("GET", url);
      final response = await client.send(request);

      if (response.statusCode != 200) {
        throw HttpException(
          "Ошибка сервера: ${response.statusCode} ${response.reasonPhrase}",
        );
      }

      final totalBytes = response.contentLength ?? -1;
      if (totalBytes <= 0) {
        throw HttpException("Сервер не указал размер файла.");
      }

      int receivedBytes = 0;
      final sink = File(zipPath).openWrite();
      try {
        await for (final chunk in response.stream) {
          sink.add(chunk);
          receivedBytes += chunk.length;
          if (totalBytes > 0) {
            onProgress((receivedBytes / totalBytes).clamp(0.0, 1.0));
          }
        }
      } finally {
        await sink.close();
      }
    } catch (e) {
      // Clean up partial download on error
      if (await File(zipPath).exists()) {
        await File(zipPath).delete();
      }
      if (e is HttpException) rethrow;
      throw HttpException("Ошибка сети: ${e.toString()}.");
    } finally {
      client.close();
    }

    // Step 2: Validate downloaded file
    final downloadedSize = await File(zipPath).length();
    if (downloadedSize < 1000) {
      await File(zipPath).delete();
      throw HttpException(
        "Файл слишком мал ($downloadedSize байт). Возможно, сервер недоступен.",
      );
    }

    onProgress(1.0);

    // Step 3: Extract ZIP
    try {
      final bytes = await File(zipPath).readAsBytes();
      final archive = ZipDecoder().decodeBytes(bytes);
      for (final entry in archive) {
        if (entry.isFile) {
          final filePath = "${modelDir.path}/${entry.name}";
          final file = File(filePath);
          await file.parent.create(recursive: true);
          await file.writeAsBytes(entry.content as List<int>);
        }
      }
    } catch (e) {
      await File(zipPath).delete();
      if (await modelDir.exists()) {
        await modelDir.delete(recursive: true);
      }
      throw FormatException(
        "Файл модели повреждён: ${e.toString()}",
      );
    }

    await File(zipPath).delete();
    cachedPath = modelDir.path;
    return cachedPath!;
  }
}
```

## Key error-handling rules

1. **Check HTTP status** — ZIP decoder crash (FormatException: Could not find End of Central Directory Record) is almost always caused by downloading an HTML error page instead of a ZIP. Check `response.statusCode != 200` first.
2. **Validate file size** — a 404 HTML page is typically 50-60 KB. Check `downloadedSize < 1000` to catch this.
3. **Clean up on failure** — delete partial ZIP and partially-extracted files before throwing. Otherwise retry will fail because files exist but are corrupt.
4. **Wrap in user-friendly messages** — raw exceptions like `FormatException: Could not find End of Central Directory Record` mean nothing to the user. Wrap in "Файл модели повреждён" or "Проверь интернет или VPN".

## Common failure modes

| Visible error | Root cause | Fix |
|---|---|---|
| `FormatException: Could not find End of Central Directory Record` | Downloaded HTML 404 instead of ZIP | Check HTTP status before processing; validate file size >= 1 KB |
| Same error, server returns 200 but file is HTML | URL changed (WordPress added date subfolder), old URL redirects or serves HTML | Verify URL with curl -sI; update config.dart to correct /2026/06/ path |
| `HttpException: Connection reset` | Network interrupted mid-download | Stream-based download auto-retries at TCP level; ensure cleanup on error |
| ZIP extracts with 0 files | ZIP file is empty despite 200 status | Check content-length header; validate ZIP header bytes `50 4B 03 04` |
