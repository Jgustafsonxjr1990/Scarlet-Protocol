# Scarlet Protocol 10 • colors for both Zsh highlighting engines.
() {
  emulate -L zsh
  typeset -gA FAST_HIGHLIGHT_STYLES ZSH_HIGHLIGHT_STYLES
  local -A tones=(
    alias                                   'fg=#63e5a3,bold'
    arg0                                    'fg=#ff4762,bold'
    assign                                  'fg=#ef9fcb'
    assign-array-bracket                    'fg=#ef9fcb'
    autodirectory                           'fg=#ff7f97,bold,underline'
    back-dollar-quoted-argument             'fg=#ff9569'
    back-double-quoted-argument             'fg=#ff9569'
    back-or-dollar-double-quoted-argument   'fg=#ff9569'
    back-quoted-argument                    'fg=#ffbd92'
    back-quoted-argument-delimiter          'fg=#ff9569'
    bracket-level-1                         'fg=#ff7f97,bold'
    bracket-level-2                         'fg=#ffcc63,bold'
    bracket-level-3                         'fg=#ef9fcb,bold'
    builtin                                 'fg=#63e5a3,bold'
    case-condition                          'fg=#ffbd92'
    case-input                              'fg=#ef9fcb'
    case-parentheses                        'fg=#d97285'
    command                                 'fg=#ff4762,bold'
    commandseparator                        'fg=#d97285'
    comment                                 'fg=#c47f8e,italic'
    correct-subtle                          'fg=#ff7f97'
    default                                 'fg=#ff5673'
    dollar-double-quoted-argument           'fg=#ff9569'
    dollar-quoted-argument                  'fg=#ffbd92'
    double-hyphen-option                    'fg=#79dac7,bold'
    double-paren                            'fg=#d97285'
    double-quoted-argument                  'fg=#ffbd92'
    double-sq-bracket                       'fg=#d97285'
    exec-descriptor                         'fg=#ef9fcb'
    for-loop-number                         'fg=#ef9fcb'
    for-loop-operator                       'fg=#d97285'
    for-loop-separator                      'fg=#ff7f97,bold'
    for-loop-variable                       'fg=#d97285'
    function                                'fg=#ff7f97,bold'
    global-alias                            'fg=#ff7f97,bold'
    globbing                                'fg=#ff7f97,bold'
    globbing-ext                            'fg=#ff7f97,bold'
    hashed-command                          'fg=#ff4762,bold'
    here-string-text                        'fg=#ffbd92'
    here-string-tri                         'fg=#ff7f97,bold'
    here-string-var                         'fg=#ef9fcb'
    history-expansion                       'fg=#ef9fcb,bold'
    incorrect-subtle                        'fg=#ff5757'
    matherr                                 'fg=#ff5757,bold'
    mathnum                                 'fg=#ef9fcb,bold'
    mathvar                                 'fg=#79dac7'
    named-fd                                'fg=#ef9fcb'
    numeric-fd                              'fg=#ef9fcb'
    optarg-number                           'fg=#ef9fcb'
    optarg-string                           'fg=#ffbd92'
    paired-bracket                          'fg=#101116,bg=#ffcc63,bold'
    path                                    'fg=#ff7f97,underline'
    path-to-dir                             'fg=#ff7f97,underline'
    path_pathseparator                      'fg=#d97285'
    path_prefix_pathseparator               'fg=#d97285'
    precommand                              'fg=#ffcc63,bold,underline'
    rc-quote                                'fg=#ff9569'
    recursive-base                          'fg=#ff5673'
    redirection                             'fg=#ff7f97,bold'
    reserved-word                           'fg=#ef9fcb,bold'
    single-hyphen-option                    'fg=#79dac7'
    single-quoted-argument                  'fg=#ffbd92'
    single-sq-bracket                       'fg=#d97285'
    subcommand                              'fg=#ff7f97'
    subtle-bg                               'bg=#46091e'
    subtle-separator                        'fg=#d97285'
    suffix-alias                            'fg=#ff7f97,underline'
    unknown-token                           'fg=#ff758d,bold,underline'
    variable                                'fg=#79dac7'

  )
  local role prefix
  local -a variants=( '' default free "${FAST_THEME_NAME:-}" )
  for role in "${(@k)tones}"; do
    if (( ${+ZSH_HIGHLIGHT_STYLES[$role]} )); then
      ZSH_HIGHLIGHT_STYLES[$role]=${tones[$role]}
    fi
    for prefix in "${variants[@]}"; do
      FAST_HIGHLIGHT_STYLES[${prefix}${role}]=${tones[$role]}
    done
  done
  typeset -ga zle_highlight
  zle_highlight=( "${(@)zle_highlight:#region:*}" 'region:fg=#fff5f7,bg=#9f0c3c,bold' )
}
