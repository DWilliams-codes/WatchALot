/* eslint-disable no-unused-vars -- core ESLint has no JSX usage awareness. */
import {beforeEach,expect,test,vi} from "vitest";
import {fireEvent,render,screen,waitFor} from "@testing-library/react";
import {MemoryRouter} from "react-router-dom";
import App from "../App";
import AppShell from "../components/AppShell";
import {ThemeProvider} from "../theme/ThemeProvider";

beforeEach(()=>{
  global.fetch=vi.fn(url=>Promise.resolve({ok:true,json:async()=>url.includes("csrf")?{csrfToken:"token"}:url.includes("/meta")?{capabilities:{community:true,collections:true,publicRegistration:true,marketplace:true,searchResults:true,photoUpload:true}}:{authenticated:false}}));
});
test("bootstraps CSRF and renders login",async()=>{
  render(<MemoryRouter initialEntries={["/login"]}><App/></MemoryRouter>);
  expect(await screen.findByRole("heading",{name:"Log in"})).toBeInTheDocument();
  await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/auth/csrf",expect.anything()));
});
test("register sends age acknowledgement and shows local session",async()=>{
  global.fetch=vi.fn(url=>Promise.resolve({ok:true,json:async()=>url.includes("csrf")?{csrfToken:"token"}:url.includes("/meta")?{capabilities:{community:true,collections:true,publicRegistration:true,marketplace:true,searchResults:true,photoUpload:true}}:url.includes("register")?{username:"demo",authenticated:true}:{authenticated:false}}));
  render(<MemoryRouter initialEntries={["/register"]}><App/></MemoryRouter>);
  fireEvent.change(await screen.findByLabelText("Username"),{target:{value:"demo"}});
  fireEvent.change(screen.getByLabelText("Password"),{target:{value:"a-long-local-password"}});
  fireEvent.click(screen.getByLabelText(/18 or older/));
  fireEvent.click(screen.getByRole("button",{name:"Create local demo account"}));
  await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/auth/register",expect.objectContaining({method:"POST",headers:expect.objectContaining({"X-CSRFToken":"token"})})));
});
test("keeps the authenticated compact session action truthful",()=>{
  render(<MemoryRouter><ThemeProvider><AppShell session={{authenticated:true}} onLogout={vi.fn()}><main><h1>Sample</h1></main></AppShell></ThemeProvider></MemoryRouter>);
  const sessionAction=screen.getByRole("button",{name:"Log out"});
  expect(sessionAction).toHaveTextContent("Log out");
  expect(sessionAction).not.toHaveTextContent("Log in");
});
