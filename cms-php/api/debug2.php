<?php
echo "__FILE__: " . __FILE__ . "\n";
echo "__DIR__: " . __DIR__ . "\n";
echo "sections.json exists: " . (file_exists(__DIR__ . "/../data/sections.json") ? "yes" : "no") . "\n";
$data = json_decode(file_get_contents(__DIR__ . "/../data/sections.json"), true);
echo "sections count: " . count($data) . "\n";
echo "first section: " . ($data[0]["id"] ?? "none") . "\n";
echo "first order: " . ($data[0]["order"] ?? "none") . "\n";

