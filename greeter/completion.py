"""Shell completion scripts for Greeter CLI."""

BASH_COMPLETION = '''
_greet_completion() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    
    # Main options
    opts="--help --language --time --list-languages --history --stats --no-save --limit --export --output --plugin --interactive"
    
    case "${prev}" in
        -l|--language)
            COMPREPLY=( $(compgen -W "en es fr de ja" -- ${cur}) )
            return 0
            ;;
        --export)
            COMPREPLY=( $(compgen -W "csv json md html" -- ${cur}) )
            return 0
            ;;
        --plugin)
            COMPREPLY=( $(compgen -W "emoji shout" -- ${cur}) )
            return 0
            ;;
        -o|--output)
            COMPREPLY=( $(compgen -f -- ${cur}) )
            return 0
            ;;
        -n|--limit)
            COMPREPLY=( $(compgen -W "5 10 20 50 100" -- ${cur}) )
            return 0
            ;;
    esac
    
    if [[ ${cur} == -* ]]; then
        COMPREPLY=( $(compgen -W "${opts}" -- ${cur}) )
        return 0
    fi
}

complete -F _greet_completion greet
'''

ZSH_COMPLETION = '''
#compdef greet

_greet() {
    local -a commands
    local -a options
    
    options=(
        '-h[Show help message]'
        '--help[Show help message]'
        '-l[Language code]:language:(en es fr de ja)'
        '--language[Language code]:language:(en es fr de ja)'
        '-t[Use time-based greeting]'
        '--time[Use time-based greeting]'
        '--list-languages[List available languages]'
        '--history[Show greeting history]'
        '--stats[Show greeting statistics]'
        '--no-save[Do not save to history]'
        '-n[Number of history entries]:limit:(5 10 20 50 100)'
        '--limit[Number of history entries]:limit:(5 10 20 50 100)'
        '--export[Export format]:format:(csv json md html)'
        '-o[Output file]:file:_files'
        '--output[Output file]:file:_files'
        '--plugin[Enable plugin]:plugin:(emoji shout)'
        '-i[Interactive mode]'
        '--interactive[Interactive mode]'
    )
    
    _arguments -s $options '*:name:'
}

_greet "$@"
'''

FISH_COMPLETION = '''
# Fish completion for greet

complete -c greet -s h -l help -d 'Show help message'
complete -c greet -s l -l language -d 'Language code' -xa 'en es fr de ja'
complete -c greet -s t -l time -d 'Use time-based greeting'
complete -c greet -l list-languages -d 'List available languages'
complete -c greet -l history -d 'Show greeting history'
complete -c greet -l stats -d 'Show greeting statistics'
complete -c greet -l no-save -d 'Do not save to history'
complete -c greet -s n -l limit -d 'Number of history entries' -xa '5 10 20 50 100'
complete -c greet -l export -d 'Export format' -xa 'csv json md html'
complete -c greet -s o -l output -d 'Output file' -r
complete -c greet -l plugin -d 'Enable plugin' -xa 'emoji shout'
complete -c greet -s i -l interactive -d 'Interactive mode'
'''


def install_completion(shell: str = "bash") -> str:
    """
    Get installation instructions for shell completion.
    
    Args:
        shell: One of 'bash', 'zsh', or 'fish'
    
    Returns:
        Installation instructions as a string
    """
    if shell == "bash":
        return f'''
# Bash Completion
# Add this to your ~/.bashrc or ~/.bash_profile:

{BASH_COMPLETION}

# Or save to a file and source it:
# greet --completion bash > ~/.greet-completion.bash
# echo 'source ~/.greet-completion.bash' >> ~/.bashrc
'''
    
    elif shell == "zsh":
        return f'''
# Zsh Completion
# Save this to ~/.zsh/completions/_greet (create directory if needed)
# Then add to ~/.zshrc: fpath=(~/.zsh/completions $fpath)

{ZSH_COMPLETION}
'''
    
    elif shell == "fish":
        return f'''
# Fish Completion
# Save this to ~/.config/fish/completions/greet.fish

{FISH_COMPLETION}
'''
    
    else:
        return f"Unknown shell: {shell}. Supported: bash, zsh, fish"


def get_completion_script(shell: str = "bash") -> str:
    """Get the raw completion script for a shell."""
    if shell == "bash":
        return BASH_COMPLETION
    elif shell == "zsh":
        return ZSH_COMPLETION
    elif shell == "fish":
        return FISH_COMPLETION
    else:
        raise ValueError(f"Unknown shell: {shell}")
