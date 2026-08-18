import {createContext,useContext,useEffect,useMemo,useState} from "react";

export const THEME_STORAGE_KEY="watchalot-theme";
export const THEME_CHOICES=["light","dark","system"];
const ThemeContext=createContext(null);

export function validTheme(value){return THEME_CHOICES.includes(value)?value:"system"}
export function systemTheme(){return globalThis.matchMedia?.("(prefers-color-scheme: dark)").matches?"dark":"light"}
export function resolvedTheme(preference){return validTheme(preference)==="system"?systemTheme():validTheme(preference)}
export function applyTheme(preference){const choice=validTheme(preference);const theme=resolvedTheme(choice);const root=document.documentElement;root.dataset.theme=theme;root.dataset.themePreference=choice;root.style.colorScheme=theme;return theme}
function savedTheme(){try{return validTheme(globalThis.localStorage?.getItem(THEME_STORAGE_KEY))}catch{return "system"}}

export function ThemeProvider({children}){const [preference,setPreferenceState]=useState(savedTheme);const [theme,setTheme]=useState(()=>resolvedTheme(savedTheme()));
  useEffect(()=>{setTheme(applyTheme(preference));if(preference!=="system")return undefined;const media=globalThis.matchMedia?.("(prefers-color-scheme: dark)");const refresh=()=>setTheme(applyTheme("system"));media?.addEventListener?.("change",refresh);return()=>media?.removeEventListener?.("change",refresh)},[preference]);
  const setPreference=next=>{const safe=validTheme(next);setPreferenceState(safe);try{globalThis.localStorage?.setItem(THEME_STORAGE_KEY,safe)}catch{/* Visual preference remains session-only when storage is unavailable. */}};
  const value=useMemo(()=>({preference,theme,setPreference}),[preference,theme]);return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>}
export function useTheme(){const value=useContext(ThemeContext);if(!value)throw new Error("useTheme must be used within ThemeProvider");return value}
