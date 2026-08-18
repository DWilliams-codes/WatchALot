export default function TransactionTimeline({status}){return <ol className="timeline" aria-label="Demo transaction status"><li>Current server status: {status||"PAYMENT_PENDING_DEMO"}</li></ol>}
