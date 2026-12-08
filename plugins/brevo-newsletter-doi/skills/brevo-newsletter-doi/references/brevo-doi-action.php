<?php
/**
 * Plugin Name: Brevo Double-Opt-in für Breakdance-Formulare
 * Description: Formularaktion „Brevo Double-Opt-in“. Schickt die Adresse an die Brevo-API, Brevo verschickt die Bestätigungsmail. API-Schlüssel als Konstante BREVO_API_KEY in wp-config.php.
 * Version: 1.0.0
 * Author: i-make.media
 *
 * Installieren: als wp-content/mu-plugins/brevo-doi-action.php ablegen (eine Datei, mu-plugins lädt keine Unterordner).
 * In wp-config.php trägt Magnus selbst ein: define( 'BREVO_API_KEY', '…' );
 * Im Breakdance-Formular unter „Actions After Submit“ die Aktion „Brevo Double-Opt-in“ wählen
 * und Listen-ID, DOI-Template-ID, Weiterleitungs-URL und Feld-IDs eintragen.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/*
 * mu-plugins laden vor Breakdance. Die Klasse wird deshalb erst auf init deklariert,
 * wenn die Basisklasse von Breakdance existiert.
 */
function imm_brevo_doi_register_action() {
	if ( ! function_exists( '\Breakdance\Forms\Actions\registerAction' ) || ! class_exists( '\Breakdance\Forms\Actions\Action' ) ) {
		return;
	}

	if ( ! class_exists( 'IMM_Brevo_DOI_Action', false ) ) {
		class IMM_Brevo_DOI_Action extends \Breakdance\Forms\Actions\Action {

			const ENDPOINT = 'https://api.brevo.com/v3/contacts/doubleOptinConfirmation';

			public static function name() {
				return 'Brevo Double-Opt-in';
			}

			public static function slug() {
				return 'imm_brevo_doi';
			}

			public static function proOnly() {
				return false;
			}

			public function controls() {
				$text = [ 'type' => 'text', 'layout' => 'vertical' ];
				return [
					\Breakdance\Elements\control( 'list_ids', 'Listen-IDs (mit Komma getrennt)', $text ),
					\Breakdance\Elements\control( 'template_id', 'DOI-Template-ID', $text ),
					\Breakdance\Elements\control( 'redirection_url', 'Weiterleitung nach Bestätigung (URL)', $text ),
					\Breakdance\Elements\control( 'email_field', 'Feld-ID E-Mail (Standard: email)', $text ),
					\Breakdance\Elements\control( 'firstname_field', 'Feld-ID Vorname (optional, Attribut FIRSTNAME)', $text ),
					\Breakdance\Elements\control( 'error_message', 'Fehlermeldung (optional)', $text ),
				];
			}

			/** Wert eines Formularfelds über seine ID. */
			private function field_value( $form, $id ) {
				foreach ( (array) $form as $field ) {
					if ( isset( $field['advanced']['id'] ) && $field['advanced']['id'] === $id ) {
						return is_array( $field['value'] ) ? implode( ', ', $field['value'] ) : (string) $field['value'];
					}
				}
				return '';
			}

			public function run( $form, $settings, $extra ) {
				$s     = $settings['actions'][ self::slug() ] ?? [];
				$fail  = trim( (string) ( $s['error_message'] ?? '' ) ) ?: 'Das hat leider nicht geklappt. Bitte versuch es später noch einmal.';
				$key   = defined( 'BREVO_API_KEY' ) ? trim( (string) BREVO_API_KEY ) : '';
				$lists = array_values( array_filter( array_map( 'intval', explode( ',', (string) ( $s['list_ids'] ?? '' ) ) ) ) );
				$tpl   = (int) ( $s['template_id'] ?? 0 );
				$url   = esc_url_raw( trim( (string) ( $s['redirection_url'] ?? '' ) ) );
				$email = sanitize_email( $this->field_value( $form, trim( (string) ( $s['email_field'] ?? '' ) ) ?: 'email' ) );

				if ( $key === '' || ! $lists || ! $tpl || $url === '' ) {
					$this->addContext( 'Brevo', 'Einstellungen unvollständig: BREVO_API_KEY, Listen-ID, Template-ID oder Weiterleitung fehlt.' );
					return [ 'type' => 'error', 'message' => $fail ];
				}
				if ( ! is_email( $email ) ) {
					return [ 'type' => 'error', 'message' => 'Bitte gib eine gültige E-Mail-Adresse ein.' ];
				}

				$body = [
					'email'          => $email,
					'includeListIds' => $lists,
					'templateId'     => $tpl,
					'redirectionUrl' => $url,
				];
				$first_id = trim( (string) ( $s['firstname_field'] ?? '' ) );
				if ( $first_id !== '' ) {
					$first = sanitize_text_field( $this->field_value( $form, $first_id ) );
					if ( $first !== '' ) {
						$body['attributes'] = [ 'FIRSTNAME' => $first ];
					}
				}

				$response = wp_remote_post( self::ENDPOINT, [
					'timeout' => 15,
					'headers' => [
						'api-key'      => $key,
						'accept'       => 'application/json',
						'content-type' => 'application/json',
					],
					'body'    => wp_json_encode( $body ),
				] );

				// Nie den Schlüssel ins Protokoll schreiben, nur Status und Antwort.
				if ( is_wp_error( $response ) ) {
					$this->addContext( 'Brevo', [ 'error' => $response->get_error_message() ] );
					return [ 'type' => 'error', 'message' => $fail ];
				}
				$code = (int) wp_remote_retrieve_response_code( $response );
				$this->addContext( 'Brevo', [ 'status' => $code, 'response' => wp_remote_retrieve_body( $response ) ] );

				if ( $code >= 200 && $code < 300 ) {
					return [ 'type' => 'success', 'message' => '' ];
				}
				return [ 'type' => 'error', 'message' => $fail ];
			}
		}
	}

	\Breakdance\Forms\Actions\registerAction( new IMM_Brevo_DOI_Action() );
}
add_action( 'init', 'imm_brevo_doi_register_action' );
