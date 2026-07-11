<?php
require '/var/www/html/wp-load.php';

$user_id = 1;
$result = WP_Application_Passwords::create_new_application_password($user_id, array('name' => 'hermes-api'));
if (is_array($result) && !empty($result[0])) {
    echo "PW: " . $result[0] . "\n";
} else {
    echo "Error: " . print_r($result, true) . "\n";
}
