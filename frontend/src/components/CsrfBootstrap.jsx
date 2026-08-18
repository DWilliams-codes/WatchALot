import {useEffect} from "react"; import {bootstrapCsrf} from "../api/client";
export default function CsrfBootstrap(){useEffect(()=>{bootstrapCsrf().catch(()=>{})},[]);return null}
