# Alias offline (opzione A)

1. `export_inbox` scrive frasi da riscrivere in INBOX.
2. Fuori da Tracegen: genera alias coerenti col tono Oracolo.
3. Metti JSONL in OUTBOX: campi `id`, `alias`, `status=BOZZA`.
4. `import_outbox` importa senza APPROVATO_AUTORE automatico.
Niente LLM nel runtime Studio.
