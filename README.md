# HoopWise for Codex and Claude Code

Use your [HoopWise](https://hoopwise.ai) account to compare players, prepare opponent briefs, and make interactive basketball charts with your team's branding. Both clients use the same plugin and connect to [HoopWise MCP](https://app.hoopwise.ai/mcp).

## Install

Choose your client and run both commands in a terminal.

### Codex

```sh
codex plugin marketplace add hoopwise/plugins
codex plugin add hoopwise@hoopwise
```

### Claude Code

```sh
claude plugin marketplace add hoopwise/plugins
claude plugin install hoopwise@hoopwise
```

Start a new session and sign in to HoopWise when prompted. Use the organization that owns the data you want to analyze. Your account determines which tools and data are available. You can check the connection with `codex mcp list` or `claude mcp list`.

## Try it

- **Analysis** — “Compare the top three teams by points per game this season. Does the order change over the last five games?”
- **Branding** — “Preview our organization’s logo and colors on a sample chart.” Attach a compact PNG or a flat SVG with a viewBox and solid hex fills.
- **Charts** — “Make an interactive scoring ranking with game history. Include the competition and season.”

Organization admins can preview and approve shared branding. Any member can set their own language, format and static aspect ratio. A one-off export leaves saved preferences unchanged. HoopWise places its logo and name in the header opposite your branding.

## Chart rendering and privacy

HoopWise renders charts on the server. No local graphics libraries, Python installation or script permissions are required. Choose HTML for an interactive version of any chart, or PNG, SVG or PDF for static graphics. On a website, use an SVG as an image and an HTML file in an iframe. Your client must support MCP images or embedded files to deliver the export. See the [plugin guide](hoopwise/README.md) for supported logo formats.

The plugin sends requests to HoopWise using your account. Shared branding is visible to your organization. Interactive HTML files contain the displayed data and work offline. Share them only with people allowed to see the underlying data.
