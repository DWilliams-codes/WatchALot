/* eslint-disable no-unused-vars -- JSX runtime is supplied by Vite. */
import {beforeEach,expect,test,vi} from "vitest";
import {fireEvent,render,screen,waitFor} from "@testing-library/react";
import {MemoryRouter} from "react-router-dom";
import App from "../App";

const listing={id:7,askingPrice:"10.00",status:"ACTIVE",watch:{brand:"Demo",model:"Watch"}};
function response(url){
  if(url.includes("csrf"))return {csrfToken:"token"};
  if(url.includes("/meta"))return {capabilities:{community:true,collections:true,publicRegistration:true,marketplace:true,searchResults:true,photoUpload:true}};
  if(url.includes("auth/session"))return {authenticated:false};
  if(url.includes("/feed"))return [{id:3,author:"demo",body:"A local post",canDelete:true,liked:false,commentCount:0}];
  if(url.includes("/posts/3/like"))return {liked:true};
  if(url.includes("/posts/3/comments"))return [{id:9,author:"demo",body:"Existing comment",canDelete:true}];
  if(url.includes("/watches/3"))return {id:3,brand:"Demo",model:"One",condition:"GOOD",photos:[{id:12,url:"/api/v1/watch-photos/12"}]};
  if(url.includes("/watches")&&!url.includes("photos"))return [{id:3,brand:"Demo",model:"One",condition:"GOOD"}];
  if(url.includes("collections"))return [];
  if(url.includes("/listings/7/offers"))return [{id:8,amount:"9",status:"PENDING"}];
  if(url.includes("/listings/7"))return listing;
  if(url.endsWith("/listings"))return [];
  if(url.includes("/transactions/7"))return {id:7,status:"PAYMENT_PENDING_DEMO",nonBinding:true,fundsMove:false,actorRole:"buyer",availableActions:["demo-payment-confirm","dispute"]};
  if(url.endsWith("/transactions"))return [];
  if(url.includes("follow-requests"))return [{id:4,from:"fan"}];
  if(url.includes("notifications"))return [{id:5,body:"A local notification",read:false}];
  if(url.endsWith("/profile"))return {username:"demo",profileVisibility:"PUBLIC",collectionVisibility:"PUBLIC"};
  if(url.includes("profiles/demo"))return {username:"demo",bio:"synthetic"};
  if(url.includes("search"))return {users:[],watches:[],listings:[]};
  return {id:1,status:"PENDING"};
}
beforeEach(()=>{global.fetch=vi.fn(url=>Promise.resolve({ok:true,json:async()=>response(url)}));});
function visit(path){return render(<MemoryRouter initialEntries={[path]}><App/></MemoryRouter>)}
test("renders collection, marketplace, notifications, and search workflows",async()=>{
  const first=visit("/collection");expect(await screen.findByRole("heading",{name:"My collection"})).toBeInTheDocument();first.unmount();
  const second=visit("/marketplace");expect(await screen.findByRole("heading",{name:"Marketplace"})).toBeInTheDocument();second.unmount();
  const third=visit("/notifications");expect(await screen.findByRole("heading",{name:"Notifications"})).toBeInTheDocument();third.unmount();
  visit("/search");fireEvent.change(await screen.findByRole("textbox",{name:"Search watches and members"}),{target:{value:"demo"}});fireEvent.click(screen.getByRole("button",{name:"Search"}));await screen.findByText(/0 members/);
});
test("submits a post, watch, profile follow, and demo offer with csrf",async()=>{
  let view=visit("/");await screen.findByRole("heading",{name:"Home feed"});fireEvent.change(screen.getByLabelText(/Share a watch/),{target:{value:"hello"}});fireEvent.click(screen.getByRole("button",{name:"Post"}));await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/posts",expect.objectContaining({headers:expect.objectContaining({"X-CSRFToken":"token"})})));view.unmount();
  view=visit("/watches/new");fireEvent.change(await screen.findByLabelText("Brand"),{target:{value:"Demo"}});fireEvent.change(screen.getByLabelText("Model"),{target:{value:"One"}});fireEvent.click(screen.getByRole("button",{name:"Save watch"}));await screen.findByText(/Watch saved/);view.unmount();
  view=visit("/profiles/demo");await screen.findByText("demo");expect(screen.getByRole("button",{name:"Save privacy"})).toBeInTheDocument();view.unmount();
  visit("/listings/7");await screen.findByText(/Demo Watch/);fireEvent.change(screen.getByLabelText("Offer amount"),{target:{value:"9"}});fireEvent.submit(screen.getByRole("button",{name:"Submit demo offer"}).closest("form"));await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/listings/7/offers",expect.anything()));
});
test("runs the visible demo transaction actor controls and gates reviews by server status",async()=>{
  visit("/transactions/7");await screen.findAllByText(/PAYMENT_PENDING_DEMO/);fireEvent.click(screen.getByRole("button",{name:"demo-payment-confirm"}));await screen.findAllByText("PAYMENT_PENDING_DEMO");expect(screen.queryByRole("button",{name:"Leave review"})).toBeNull();
});
test("shows loaded cards and safe request errors",async()=>{
  global.fetch=vi.fn(url=>Promise.resolve({ok:!url.includes("/feed"),json:async()=>{
    if(url.includes("csrf"))return {csrfToken:"token"};if(url.includes("/meta"))return {capabilities:{community:true,collections:true,publicRegistration:true,marketplace:true,searchResults:true,photoUpload:true}};if(url.includes("auth/session"))return {authenticated:true,username:"demo"};
    if(url.includes("/watches"))return [{id:1,brand:"Demo",model:"One",condition:"GOOD"}];
    if(url.includes("/listings"))return [listing];if(url.includes("transactions"))return [{id:2,status:"COMPLETED_DEMO"}];
    if(url.includes("notifications"))return [{id:1,body:"A local notification"}];return {error:{message:"Safe local error"}};
  }}));
  let view=visit("/");expect(await screen.findByText("Safe local error")).toBeInTheDocument();view.unmount();
  view=visit("/collection");expect(await screen.findByText(/Demo One/)).toBeInTheDocument();view.unmount();
  view=visit("/marketplace");expect(await screen.findByText(/Demo Watch/)).toBeInTheDocument();view.unmount();
  view=visit("/transactions");expect(await screen.findByText(/Transaction 2/)).toBeInTheDocument();view.unmount();
  visit("/notifications");expect(await screen.findByText("A local notification")).toBeInTheDocument();
});
test("supports edit and exposes failed detail requests safely",async()=>{
  let view=visit("/watches/3/edit");expect(await screen.findByRole("heading",{name:"Edit watch"})).toBeInTheDocument();view.unmount();
  global.fetch=vi.fn(url=>Promise.resolve({ok:!url.includes("/listings/9"),json:async()=>url.includes("csrf")?{csrfToken:"token"}:url.includes("/meta")?{capabilities:{community:true,collections:true,publicRegistration:true,marketplace:true,searchResults:true,photoUpload:true}}:url.includes("auth/session")?{authenticated:false}:{error:{message:"Not visible in local demo"}}}));
  view=visit("/listings/9");expect(await screen.findByRole("alert")).toHaveTextContent("Not visible in local demo");view.unmount();
  visit("/demo/about");expect(await screen.findByRole("heading",{name:"Demo safety and photo credits"})).toBeInTheDocument();
});

test("runs the remaining privacy, collection, listing, and notification controls",async()=>{
  let view=visit("/profiles/demo");await screen.findByText("demo");fireEvent.change(screen.getByLabelText("Profile visibility"),{target:{value:"PRIVATE"}});fireEvent.change(screen.getByLabelText("Collection visibility"),{target:{value:"PARTIAL"}});fireEvent.click(screen.getByRole("button",{name:"Save privacy"}));await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/profile",expect.objectContaining({method:"PATCH"})));fireEvent.click(screen.getByRole("button",{name:"Accept"}));view.unmount();
  view=visit("/");await screen.findByRole("heading",{name:"Home feed"});await screen.findByText("A local post");fireEvent.click(screen.getByRole("button",{name:"Like"}));await screen.findByRole("button",{name:"Unlike"});fireEvent.click(screen.getByRole("button",{name:"Unlike"}));await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/posts/3/like",expect.objectContaining({method:"DELETE"})));fireEvent.change(screen.getByLabelText("Add comment"),{target:{value:"Real comment"}});fireEvent.click(screen.getByRole("button",{name:"Add comment"}));fireEvent.click(screen.getByRole("button",{name:"Delete comment"}));fireEvent.click(screen.getByRole("button",{name:"Delete my post"}));await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/posts/3",expect.objectContaining({method:"DELETE"})));view.unmount();
  view=visit("/collection");await screen.findByText(/Demo One/);fireEvent.change(screen.getByLabelText("Watch ID to list"),{target:{value:"3"}});fireEvent.change(screen.getByLabelText("Asking price"),{target:{value:"100"}});fireEvent.change(screen.getByLabelText("Condition disclosure"),{target:{value:"synthetic"}});fireEvent.click(screen.getByRole("button",{name:"Create local listing"}));fireEvent.click(screen.getByRole("button",{name:"Delete"}));await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/watches/3",expect.anything()));view.unmount();
  view=visit("/watches/3/edit");await screen.findByRole("heading",{name:"Edit watch"});await screen.findByDisplayValue("Demo");fireEvent.change(screen.getByLabelText("Brand"),{target:{value:"X"}});fireEvent.change(screen.getByLabelText("Model"),{target:{value:"Y"}});fireEvent.click(screen.getByRole("button",{name:"Save watch"}));await screen.findByText(/Watch saved/);fireEvent.click(screen.getByRole("button",{name:"Delete photo"}));fireEvent.change(screen.getByLabelText("Watch photo"),{target:{files:[new File(["photo"],"demo.png",{type:"image/png"})]}});fireEvent.click(screen.getByRole("button",{name:"Upload photo"}));await screen.findByText(/Photo uploaded/);view.unmount();
  view=visit("/marketplace");await screen.findByRole("heading",{name:"Marketplace"});fireEvent.change(screen.getByLabelText("Filter by brand"),{target:{value:"Demo"}});await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/listings?brand=Demo",expect.anything()));view.unmount();
  view=visit("/listings/7");await screen.findByText(/Demo Watch/);fireEvent.click(screen.getByRole("button",{name:"Accept offer"}));fireEvent.click(screen.getByRole("button",{name:"Decline offer"}));fireEvent.click(screen.getByRole("button",{name:"Counter offer"}));fireEvent.change(screen.getByLabelText("New asking price"),{target:{value:"12"}});fireEvent.click(screen.getByRole("button",{name:"Update my listing"}));fireEvent.change(screen.getByLabelText("Report reason"),{target:{value:"synthetic report"}});fireEvent.click(screen.getByRole("button",{name:"Report listing"}));await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/reports",expect.anything()));view.unmount();
  view=visit("/notifications");await screen.findByText("A local notification");fireEvent.click(screen.getByRole("button",{name:"Mark read"}));await screen.findByText("Notification marked read.");
});

test("uses the authenticated session branch and logout action",async()=>{
  global.fetch=vi.fn(url=>Promise.resolve({ok:true,json:async()=>url.includes("csrf")?{csrfToken:"token"}:url.includes("/meta")?{capabilities:{community:true,collections:true,publicRegistration:true,marketplace:true,searchResults:true,photoUpload:true}}:url.includes("auth/session")?{authenticated:true,username:"demo"}:url.includes("feed")?[]:{authenticated:false,csrfToken:"next"}}));
  visit("/");await screen.findByRole("button",{name:"Log out"});fireEvent.click(screen.getByRole("button",{name:"Log out"}));await waitFor(()=>expect(fetch).toHaveBeenCalledWith("/api/v1/auth/logout",expect.anything()));
});

test("hydrates private owner settings, preserves them on save, and hides controls for another profile",async()=>{
  global.fetch=vi.fn((url,options={})=>Promise.resolve({ok:true,json:async()=>{
    if(url.includes("csrf"))return {csrfToken:"token"};if(url.includes("/meta"))return {capabilities:{community:true,collections:true,publicRegistration:true,marketplace:true,searchResults:true,photoUpload:true}};if(url.includes("auth/session"))return {authenticated:true,username:"demo"};
    if(url.endsWith("/profile"))return {username:"demo",profileVisibility:"PRIVATE",collectionVisibility:"PARTIAL"};
    if(url.includes("profiles/demo"))return {username:"demo",bio:"owner"};if(url.includes("profiles/other"))return {username:"other",bio:"other"};return [];
  }}));
  let view=visit("/profiles/demo");await screen.findByDisplayValue("PRIVATE");expect(screen.getByLabelText("Collection visibility")).toHaveValue("PARTIAL");fireEvent.click(screen.getByRole("button",{name:"Save privacy"}));await waitFor(()=>{const save=fetch.mock.calls.find(call=>call[0]==="/api/v1/profile"&&call[1]?.method==="PATCH");expect(JSON.parse(save[1].body)).toEqual({profile_visibility:"PRIVATE",collection_visibility:"PARTIAL"})});view.unmount();
  visit("/profiles/other");await screen.findByRole("heading",{name:"other"});expect(screen.queryByRole("button",{name:"Save privacy"})).toBeNull();expect(screen.getByRole("button",{name:"Follow"})).toBeInTheDocument();
});
