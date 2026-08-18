/* eslint-disable no-unused-vars -- JSX runtime is supplied by Vite. */
import Icon from "./Icon";import {useTheme} from "../theme/ThemeProvider";
const labels={light:"Light",dark:"Dark",system:"System"};
export default function ThemeToggle(){const {preference,setPreference}=useTheme();return <label className="theme-toggle"><span className="sr-only">Color theme</span><Icon name={preference==="system"?"monitor":preference} aria-hidden="true"/><select aria-label={`Color theme, ${labels[preference]} selected`} value={preference} onChange={event=>setPreference(event.target.value)}><option value="system">System</option><option value="light">Light</option><option value="dark">Dark</option></select></label>}
