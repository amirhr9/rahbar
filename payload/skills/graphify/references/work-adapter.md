# Work adapter

The official graphifyy 0.9.80 runtime supplies AST extraction, graph queries, local clustering, visual exports and a stdio MCP server. The adapter provides document text extraction and an evidence-checked semantic import. Semantic interpretation uses the current assistant; it does not silently select API keys or invoke an external provider.

Scope: user-selected local files. Python dependencies and the bundled vis-network 9.1.6 frontend are version pinned. The visualization dependency has an integrity check and upstream license. The full upstream instruction bundle remains excluded. This does not prevent using the supported installed SDK features.

MCP is a real local stdio client/server bridge called from the skill. It is not a native connector added to the ChatGPT tools menu. Only graph-read tools are exposed. Each call exits, and background auto-refresh/query logging are disabled. No global editor hooks, remote HTTP exposure, cloud transfers or integrations with other installed skills are enabled.

Text-based PDF, DOCX and XLSX parsers are installed. Scanned PDFs, images, audio and video need separate workflows. Upstream model-based document extraction is not enabled; the source-quoted assistant workflow is provided instead. Exact quotes establish provenance but do not prove an inferred relationship: the assistant must still check its interpretation.
