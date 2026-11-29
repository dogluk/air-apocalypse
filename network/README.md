# Network

Who works on India's air: labs, organisations, funders and people this project reads, builds on or
wants to learn from. One file, [`network.toml`](network.toml), feeds two places:

| Where | What | How |
| --- | --- | --- |
| [airhealth.dev/network](https://airhealth.dev/network/) | Public cards: what each does, which [open-work](../docs/open-work.md) items they could help close, how well checked | `site/network_page.py`, run by `site/build.sh` |
| Attio (lists "Air network: people" and "Air network: orgs") | The same public fields, plus email, outreach stage and notes, which never enter this repository | `network/sync_attio.py` |

## Rules

- **Public facts only in the file.** No email addresses, phone numbers, outreach status or private
  notes. The build fails if anything shaped like an email address appears outside a comment.
- **Read before written.** `seen` says how far each entry was checked: `O` read at source, `S` seen in a
  search result, `R` recalled and unchecked. Roles and places go in only when read somewhere; when in
  doubt, leave the field out.
- **Anyone can ask to be left off**, and is.

## Adding someone

Add an `[[entry]]` (fields are described at the top of `network.toml`), then:

```
.venv/bin/python -m pytest site/tests -q          # validates the file
bash site/build.sh                                # renders /network/
python network/sync_attio.py                      # dry run against Attio
python network/sync_attio.py --write --contacts docs/private/network-contacts.toml
```

`docs/private/network-contacts.toml` (git-ignored) holds published work emails keyed by entry id, each
with the page it was published on. People are matched in Attio by email, then by exact name; a same-name
record that holds other addresses is treated as someone else, and `attio = "new"` under an id forces a
new record when a namesake is already there. The dry run prints every match; read them before `--write`. The sync adds an email only to people who have none in Attio, never
edits records that already exist, and never resets an entry's stage, so outreach kept in Attio survives
every sync.
