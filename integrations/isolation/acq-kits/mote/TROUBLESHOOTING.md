# Troubleshooting — mote kit

## `mote: not installed`

The checkout failed at the last start. The startup output says why, and git's
own output is in the log:

```bash
acq exec <sandbox> -- sh -c 'cat ~/.local/state/mote-kit/install.log'
```

Common causes are an egress policy without `github.com`, and a base image
without git or Python 3.10. Fix the cause and restart the sandbox.

## `mote: cannot use acq's provider input`

The provider kit's facts or catalog are malformed, use a protocol other than
`openai-compatible`, or name more than one provider. mote stops here and does
not guess. Fix the provider kit and recreate the sandbox, or write
`~/.mote/config.json` by hand.

## `no owner`

mote's first run had no terminal to ask at. Set `owner` in
`~/.mote/config.json`.

## mote asks for an Anthropic key, or uses an old model list

mote's home was made with no provider input, or before the catalog changed. The
kit fills in a new home only. If there is nothing in the home to keep, move it
away and run `mote` again:

```bash
acq exec <sandbox> -- sh -c 'mv ~/.mote ~/.mote.old'
```

## Certificate errors

Behind a TLS-inspecting proxy, add the `zscaler-ca-certificate` kit, or make
sure the backend sets `PROXY_CA_CERT_B64`. The installer builds a bundle from
that variable at each start, and mote uses it unless `SSL_CERT_FILE` is set.
