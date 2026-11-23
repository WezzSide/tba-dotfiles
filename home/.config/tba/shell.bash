# TBA // OS shell layer. Sourced from ~/.bashrc; remove that line to turn it all off.
[[ $- == *i* ]] || return

# --- palette for tools that read env vars
export TBA_ACCENT='#ff1744' TBA_STATUS='#43f05d' TBA_CANVAS='#050608'

# --- modern replacements (only when installed)
if command -v eza >/dev/null; then
    export EZA_COLORS="di=1;38;2;255;23;68:ex=38;2;67;240;93:ln=38;2;156;163;175:fi=38;2;229;231;235:\
ur=38;2;156;163;175:uw=38;2;255;189;102:ux=38;2;67;240;93:ue=38;2;67;240;93:gr=38;2;107;114;128:gw=38;2;107;114;128:\
gx=38;2;107;114;128:tr=38;2;107;114;128:tw=38;2;107;114;128:tx=38;2;107;114;128:sn=38;2;229;231;235:sb=38;2;107;114;128:\
uu=38;2;156;163;175:un=38;2;255;189;102:da=38;2;107;114;128:hd=4;38;2;156;163;175:\
ga=38;2;67;240;93:gm=38;2;255;189;102:gd=38;2;255;23;68:gv=38;2;117;214;162:gt=38;2;117;214;162"
    # icons need a Nerd Font in the terminal (JetBrainsMono Nerd Font); TBA_ICONS=0 turns them off
    _eza_icons=; fc-list -q 'JetBrainsMono Nerd Font' 2>/dev/null && [[ ${TBA_ICONS:-1} != 0 ]] && _eza_icons=' --icons=auto'
    alias ls="eza --group-directories-first$_eza_icons"
    alias ll="eza -lah --git --group-directories-first --time-style=long-iso$_eza_icons"
    alias la="eza -a --group-directories-first$_eza_icons"
    alias lt="eza --tree --level=2 --group-directories-first$_eza_icons"
    unset _eza_icons
fi
if command -v bat >/dev/null; then
    export BAT_THEME='TBA-Void-Black'
    export MANPAGER="sh -c 'col -bx | bat -l man -p'" MANROFFOPT='-c'
    alias cat='bat --paging=never --style=plain'
fi

# --- fzf: TBA colours, fd as source, Ctrl+R / Ctrl+T / Alt+C bindings
if command -v fzf >/dev/null; then
    export FZF_DEFAULT_OPTS="--height=45% --layout=reverse --border=sharp --info=inline-right \
--prompt='› ' --pointer='▌' --marker='◆' \
--color=bg:-1,bg+:#121317,fg:#9ca3af,fg+:#e5e7eb,hl:#ff1744,hl+:#ff1744 \
--color=border:#2a2d35,prompt:#ff1744,pointer:#ff1744,marker:#43f05d,info:#6b7280,spinner:#ff1744,header:#6b7280"
    if command -v fd >/dev/null; then
        export FZF_DEFAULT_COMMAND='fd --type f --hidden --exclude .git'
        export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"
        export FZF_ALT_C_COMMAND='fd --type d --hidden --exclude .git'
    fi
    command -v bat >/dev/null && export FZF_CTRL_T_OPTS="--preview 'bat --color=always --style=numbers --line-range=:200 {}'"
    [[ -r /usr/share/doc/fzf/examples/key-bindings.bash ]] && . /usr/share/doc/fzf/examples/key-bindings.bash
fi

command -v zoxide >/dev/null && eval "$(zoxide init bash)"

# --- per-project tool versions (mise) and env vars (direnv: `direnv allow` once per project)
command -v mise >/dev/null && eval "$(mise activate bash)"
command -v direnv >/dev/null && eval "$(direnv hook bash)"

# --- atuin takes over Ctrl+R (fzf keeps Ctrl+T / Alt+C); needs bash-preexec, which starship also uses
if command -v atuin >/dev/null && [[ -r ~/.config/tba/bash-preexec.sh ]]; then
    . ~/.config/tba/bash-preexec.sh
    eval "$(atuin init bash --disable-up-arrow)"
fi

# --- yazi: `y` opens it and cds to wherever you quit
if command -v yazi >/dev/null; then
    y() {
        local tmp; tmp=$(mktemp -t yazi-cwd.XXXXXX)
        yazi "$@" --cwd-file="$tmp"
        local cwd; cwd=$(<"$tmp")
        [[ -n $cwd && $cwd != "$PWD" ]] && builtin cd -- "$cwd"
        rm -f -- "$tmp"
    }
fi
command -v lazygit >/dev/null && alias lg='lazygit'

# --- history that survives many open terminals
HISTSIZE=50000 HISTFILESIZE=100000 HISTCONTROL=ignoreboth:erasedups
shopt -s histappend
PROMPT_COMMAND="history -a${PROMPT_COMMAND:+; $PROMPT_COMMAND}"

# --- banner: full in a fresh terminal window, one line in editors, never in nested shells
if [[ ${TBA_BANNER:-1} != 0 && -z $TBA_BANNER_SHOWN && -x ~/.local/bin/tba-banner ]]; then
    export TBA_BANNER_SHOWN=1
    case ${TERM_PROGRAM:-} in
        vscode) ~/.local/bin/tba-banner --compact ;;
        *) ~/.local/bin/tba-banner ;;
    esac
fi
