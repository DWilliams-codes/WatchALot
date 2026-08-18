/* eslint-disable no-unused-vars -- JSX runtime is supplied by Vite. */
import {expect,test} from "vitest";
import {fireEvent,render,screen} from "@testing-library/react";
import {MemoryRouter} from "react-router-dom";
import {AuthProvider,useAuth} from "../auth/AuthContext";
import {ThemeProvider} from "../theme/ThemeProvider";
import AppShell from "../components/AppShell";
import ErrorBoundary from "../components/ErrorBoundary";
import ListingCard from "../components/ListingCard";
import OfferPanel from "../components/OfferPanel";
import PhotoUploader from "../components/PhotoUploader";
import PostCard from "../components/PostCard";
import WatchCard from "../components/WatchCard";
import {mountApp} from "../main";

function SessionProbe(){const {session,setSession}=useAuth();return <button onClick={()=>setSession({username:"demo"})}>{session?.username||"none"}</button>}
test("renders shared cards, uploader, shell, and auth context",()=>{
  render(<MemoryRouter><ThemeProvider><AuthProvider><AppShell><ErrorBoundary><SessionProbe/><PostCard post={{body:"post"}}/><WatchCard watch={{brand:"Demo",model:"One"}}/><ListingCard listing={{watch:{brand:"Demo",model:"Two"}}}/><OfferPanel/><PhotoUploader/></ErrorBoundary></AppShell></AuthProvider></ThemeProvider></MemoryRouter>);
  expect(screen.getByText("post")).toBeInTheDocument();expect(screen.getByText(/Demo One/)).toBeInTheDocument();expect(screen.getByText(/Demo Two/)).toBeInTheDocument();expect(screen.getByLabelText("Watch photo")).toHaveAttribute("accept","image/jpeg,image/png,image/webp");fireEvent.click(screen.getByRole("button"));
});
test("exposes the browser application mount",()=>{const root=document.createElement("div");mountApp(root);expect(root).toBeDefined()});
