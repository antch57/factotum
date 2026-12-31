# Design

The launcher seeds the file, so every new or existing workspace gets one without the lead having to
remember. It is created with exclusive mode, so a user's file is safe; a write failure warns and the
launch goes on. The content is kept by the lead through `lead.md`, not by code. A client with its own
`lead.md` still gets the file but not the instruction.
