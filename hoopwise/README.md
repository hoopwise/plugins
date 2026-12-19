# HoopWise

Connect to HoopWise to compare players, prepare an opponent brief or publish a chart in your organization's style. Sign in with your HoopWise account when prompted. Available basketball data and tools depend on your organization. The plugin connects to https://app.hoopwise.ai/mcp and uses your existing access.

Ask “Set up our chart branding” to preview a logo, colors, typography and editorial defaults. An organization admin can approve changes for all members. Ask “Use Greek and square PNGs for my charts” to save your own preferences. Ask “Reset my language to the organization default” to inherit it again.

The assistant sends proposed chart settings and the prepared logo to HoopWise for validation. Save only after reviewing the audience and preview. Personal settings are private to the signed-in member within this organization. Organization settings, including editorial guidance and the logo, are shared with its members. Keep secrets out of all fields.

Upload only your organization's own logo. You can move it between header corners or remove it. HoopWise automatically adds its watermark across the plotted data and the `Data: HoopWise` source line below every chart. Both stay in place when you change or reset your branding.

Choose HTML for interactive rankings and game histories, or PNG, SVG or PDF for static graphics. An HTML file contains the chart data and opens offline. Treat the file as sensitive when it contains private information.

Python rendering needs Python 3.10+, Cairo and the packages in [requirements.txt](skills/charts/scripts/requirements.txt). Use a virtual environment. For logos, use PNG or a self-contained SVG with solid fills and outlined shapes. Convert complex artwork to PNG before importing. Other clients can use their own renderer with the supplied marks.
