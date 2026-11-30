# Use default modern completion system, needs to be in top

if ! command -v compinit >/dev/null ; then
	autoload -Uz +X compinit
	compinit
	functions[compinit]=$'print -u2 \'compinit being called at \'${funcfiletrace[1]}'${functions[compinit]}
fi

if ! command -v bashcompinit >/dev/null ; then
	autoload -Uz +X bashcompinit
	bashcompinit
	functions[bashcompinit]=$'print -u2 \'bashcompinit being called at \'${funcfiletrace[1]}'${functions[bashcompinit]}
fi
