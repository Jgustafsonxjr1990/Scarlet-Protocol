-- SPDX-License-Identifier: GPL-3.0-or-later
vim.o.background = "dark"
vim.cmd("highlight clear")
local palette = require("scarlet_palette_10")
local c = palette.colors
local available, base16 = pcall(require, "base16-colorscheme")
if available then
  base16.setup(palette.syntax)
else
  for group, key in pairs({
    Constant="base09", Number="base09", String="base0B", Identifier="base08",
    Function="base0D", Statement="base0E", PreProc="base0C", Type="base0A",
    Special="base0C", Operator="base05", Delimiter="base04",
  }) do
    vim.api.nvim_set_hl(0, group, {fg=palette.syntax[key]})
  end
end
vim.g.colors_name = "scarlet-protocol-10"
for i, color in ipairs(palette.ansi) do vim.g["terminal_color_" .. (i - 1)] = color end
for group, attrs in pairs({
  Normal={fg=c.fg,bg=c.bg}, NormalNC={fg=c.fg,bg=c.bg},
  NormalFloat={fg=c.soft,bg=c.header}, FloatBorder={fg=c.edge,bg=c.header},
  FloatTitle={fg=c.soft,bg=c.header,bold=true}, Cursor={fg=c.bg,bg=c.cursor},
  CursorLine={bg=c.bg_alt}, CursorColumn={bg=c.bg_alt},
  CursorLineNr={fg=c.soft,bg=c.bg_alt,bold=true}, LineNr={fg=c.border,bg=c.bg},
  SignColumn={fg=c.muted,bg=c.bg}, WinSeparator={fg=c.edge}, Visual={bg=c.selection,fg=c.bright},
  Pmenu={fg=c.soft,bg=c.header}, PmenuSel={fg=c.bright,bg=c.selection,bold=true},
  Search={fg=c.bg,bg=c.yellow}, IncSearch={fg=c.bg,bg=c.soft,bold=true},
  MatchParen={fg=c.bright,bg=c.selection,bold=true}, Comment={fg=c.border,italic=true},
  DiagnosticError={fg=c.red}, DiagnosticWarn={fg=c.yellow}, DiagnosticInfo={fg=c.soft},
  DiagnosticHint={fg=c.cyan}, WarningMsg={fg=c.yellow}, ErrorMsg={fg=c.red,bold=true},
  Directory={fg=c.soft,bold=true}, StatusLine={fg=c.fg,bg=c.header},
  WinBar={fg=c.soft,bg=c.header}, TabLineSel={fg=c.soft,bg=c.surface,bold=true},
}) do vim.api.nvim_set_hl(0,group,attrs) end
