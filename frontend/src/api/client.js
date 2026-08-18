let csrfToken="";
export function acceptCsrf(value){if(value?.csrfToken)csrfToken=value.csrfToken;return csrfToken}

export async function bootstrapCsrf(){
  const response=await fetch("/api/v1/auth/csrf",{credentials:"same-origin"});
  if(!response.ok)throw new Error("Unable to prepare this local demo session.");
  const value=await response.json();
  acceptCsrf(value);
  return csrfToken;
}

export async function api(path,options={}){
  const method=(options.method||"GET").toUpperCase();
  if(method!=="GET"&&!csrfToken)await bootstrapCsrf();
  const headers={...(options.headers||{})};
  if(method!=="GET")headers["X-CSRFToken"]=csrfToken;
  const response=await fetch(`/api/v1${path}`,{credentials:"same-origin",...options,headers,method});
  let value;
  try{value=await response.json()}catch{value={error:{message:"The local demo returned an invalid response."}}}
  acceptCsrf(value);
  if(!response.ok)throw new Error(value.error?.message||"Local demo request failed.");
  return value;
}
