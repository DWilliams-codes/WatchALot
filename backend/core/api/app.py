"""Local-demo API handlers. Provider integrations are intentionally absent."""
import json
import mimetypes
from datetime import timedelta
from decimal import Decimal, InvalidOperation
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import FileResponse, Http404
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from core.models import AuditEvent, Comment, Follow, Listing, MarketplaceTransaction, Notification, Offer, Post, PostLike, Profile, Report, Review, WatchItem, WatchPhoto
from core.policies import can_view, can_view_collection, can_view_watch
from core.responses import data, error
from core.services.follows import request as follow_request
from core.services.offers import accept as accept_offer, counter as counter_offer, decline as decline_offer, expire
from core.services.listings import ListingExists, create as create_listing
from core.services.transactions import transition, complete_due_inspection
from core.validators import validate_photo
from core.services.idempotency import IdempotencyConflict, IdempotencyKeyRequired, execute, require_key
from core.throttle import limited

def body(request):
    try: return json.loads(request.body or "{}")
    except json.JSONDecodeError: return None
def idempotent(request, value, status, producer):
    try: key=require_key(request); profile=me(request)
    except IdempotencyKeyRequired as exc:return error("idempotency_required",str(exc))
    try:
        operation=f"{request.method}:{request.path}"
        existing=execute(profile,operation,key,value,lambda:(status,producer()))
    except IdempotencyConflict:return error("idempotency_conflict","This Idempotency-Key was used for a different request.",409)
    return data(existing[1],existing[0])
def me(request):
    try: return request.user.profile
    except Profile.DoesNotExist: raise Http404
def page(qs, request):
    try: size=min(max(int(request.GET.get("pageSize",20)),1),50); number=max(int(request.GET.get("page",1)),1)
    except ValueError: size,number=20,1
    return qs[(number-1)*size:number*size]
def watch_json(item): return {"id":item.id,"brand":item.brand,"model":item.model,"reference":item.reference,"box":item.box,"papers":item.papers,"condition":item.condition,"notes":item.notes,"description":item.notes,"isPublic":item.is_public,"saleStatus":item.sale_status,"ownerValue":str(item.owner_value) if item.owner_value is not None else None,"ownershipDisclosure":item.ownership_disclosure}
WATCH_CONDITIONS={"NEW","EXCELLENT","GOOD","FAIR","POOR"}
WATCH_SALE_STATUSES={"NOT_LISTED","FOR_SALE","SOLD"}
def watch_values(value, existing=None):
    value=value or {}
    result={}
    for field,limit in (("brand",80),("model",120),("reference",80),("condition",20),("notes",1000),("ownership_disclosure",500)):
        api_name={"ownership_disclosure":"ownershipDisclosure"}.get(field,field)
        if field in {"brand","model"} and existing is None and not str(value.get(api_name," ")).strip(): raise ValueError("Brand and model are required.")
        if api_name in value: result[field]=str(value[api_name]).strip()[:limit]
    if "description" in value and "notes" not in value: result["notes"]=str(value["description"]).strip()[:1000]
    condition=result.get("condition", existing.condition if existing else "GOOD")
    if condition not in WATCH_CONDITIONS: raise ValueError("Choose a supported watch condition.")
    result["condition"]=condition
    sale_status=value.get("saleStatus", existing.sale_status if existing else "NOT_LISTED")
    if sale_status not in WATCH_SALE_STATUSES: raise ValueError("Choose a supported sale status.")
    result["sale_status"]=sale_status
    for api_name,field in (("box","box"),("papers","papers"),("isVisible","is_visible"),("isPublic","is_public")):
        snake=field
        raw=value.get(api_name,value.get(snake,None))
        if raw is not None:
            if not isinstance(raw,bool): raise ValueError(f"{api_name} must be true or false.")
            result[field]=raw
    if "ownerValue" in value:
        try: owner_value=Decimal(str(value["ownerValue"])) if value["ownerValue"] not in (None,"") else None
        except InvalidOperation: raise ValueError("Owner value must be a positive amount.")
        if owner_value is not None and owner_value<=0: raise ValueError("Owner value must be a positive amount.")
        result["owner_value"]=owner_value
    return result
def listing_json(item): return {"id":item.id,"watch":watch_json(item.watch),"askingPrice":str(item.asking_price),"status":item.status,"seller":item.seller.username,"conditionDisclosure":item.condition_disclosure,"aftermarketDisclosure":item.aftermarket_disclosure,"demo":True,"nonBinding":True}

@login_required
@require_http_methods(["GET","PATCH"])
def profile(request):
    p=me(request)
    if request.method=="PATCH":
        value=body(request)
        if value is None:return error("invalid_json","Invalid request data.")
        for key in ("bio","city_state","profile_visibility","collection_visibility"):
            if key in value:setattr(p,key,value[key])
        if p.profile_visibility not in {"PUBLIC", "FOLLOWERS", "PARTIAL", "PRIVATE"} or p.collection_visibility not in {"PUBLIC", "FOLLOWERS", "PARTIAL", "PRIVATE"}: return error("invalid_visibility", "Choose a supported visibility setting.")
        p.save()
    return data({"username":p.username,"bio":p.bio,"cityState":p.city_state,"profileVisibility":p.profile_visibility,"collectionVisibility":p.collection_visibility,"ageAttested":bool(p.age_attested_at)})
@require_http_methods(["GET"])
def profile_detail(request,username):
    p=Profile.objects.filter(username=username).first()
    if not p or not can_view(p,request.user): raise Http404
    return data({"username":p.username,"bio":p.bio,"cityState":p.city_state,"profileVisibility":p.profile_visibility,"collectionVisibility":p.collection_visibility})
@login_required
@require_http_methods(["POST","DELETE"])
def follow(request,username):
    target=Profile.objects.filter(username=username).first()
    if not target: raise Http404
    if request.method=="DELETE": Follow.objects.filter(from_profile=me(request),to_profile=target).delete(); return data({"ok":True})
    try: edge=follow_request(me(request),target)
    except ValueError as exc:return error("invalid_follow",str(exc))
    return data({"status":edge.status},201)
@login_required
@require_http_methods(["GET"])
def follow_requests(request): return data([{"id":x.id,"from":x.from_profile.username} for x in Follow.objects.filter(to_profile=me(request),status=Follow.PENDING)])
@login_required
@require_http_methods(["POST"])
def follow_request_action(request,item_id,action):
    if action not in {"accept","decline"}:return error("unsupported_action","That follow action is not supported.",400)
    item=Follow.objects.filter(pk=item_id,to_profile=me(request),status=Follow.PENDING).first()
    if not item:raise Http404
    item.status=Follow.ACCEPTED if action=="accept" else Follow.DECLINED;item.save(update_fields=["status"])
    if item.status==Follow.ACCEPTED:Notification.objects.create(profile=item.from_profile,kind="follow_accepted",body="Your local demo follow request was accepted.")
    return data({"status":item.status})
@require_http_methods(["GET"])
def collection(request,username):
    target=Profile.objects.filter(username=username).first()
    if not target or not can_view_collection(target,request.user):raise Http404
    return data([watch_json(x) for x in WatchItem.objects.filter(profile=target,is_visible=True) if can_view_watch(x, request.user)])
@require_http_methods(["GET"])
def search(request):
    term=str(request.GET.get("q", ""))[:80]
    users=[x.username for x in Profile.objects.filter(username__icontains=term)[:50] if can_view(x,request.user)]
    watches=[watch_json(x) for x in WatchItem.objects.select_related("profile").filter(brand__icontains=term,is_visible=True)[:50] if can_view_watch(x,request.user)]
    listings=[listing_json(x) for x in Listing.objects.select_related("watch","watch__profile","seller").filter(status=Listing.ACTIVE,watch__brand__icontains=term)[:50] if can_view_watch(x.watch,request.user)]
    return data({"users":users,"watches":watches,"listings":listings})
@login_required
@require_http_methods(["GET"])
def feed(request):
    posts=Post.objects.select_related("profile").order_by("-created_at")
    profile=me(request)
    return data([{"id":x.id,"body":x.body,"author":x.profile.username,"canDelete":x.profile_id==profile.id,"liked":PostLike.objects.filter(post=x,profile=profile).exists(),"commentCount":x.comment_set.count()} for x in page([x for x in posts if can_view(x.profile,request.user)],request)])
@login_required
@require_http_methods(["POST"])
def posts(request):
    value=body(request) or {}; text=str(value.get("body","")).strip()
    if not text:return error("invalid_post","Post text is required.")
    return idempotent(request,value,201,lambda:({"id":Post.objects.create(profile=me(request),body=text).id,"body":text}))
@login_required
@require_http_methods(["DELETE"])
def post(request, post_id):
    item=Post.objects.filter(pk=post_id,profile=me(request)).first()
    if not item: raise Http404
    item.delete(); return data({"ok":True})
@login_required
@require_http_methods(["GET","POST"])
def comments(request,post_id):
    item=Post.objects.select_related("profile").filter(pk=post_id).first()
    if not item or not can_view(item.profile,request.user): raise Http404
    if request.method=="GET": return data([{"id":x.id,"body":x.body,"author":x.profile.username,"canDelete":x.profile_id==me(request).id} for x in item.comment_set.select_related("profile")])
    value=body(request) or {}; text=str(value.get("body","")).strip()
    if not text:return error("invalid_comment","Comment text is required.")
    return idempotent(request,value,201,lambda:({"id":Comment.objects.create(post=item,profile=me(request),body=text).id,"body":text}))
@login_required
@require_http_methods(["DELETE"])
def comment(request,item_id):
    item=Comment.objects.filter(pk=item_id,profile=me(request)).first()
    if not item:raise Http404
    item.delete();return data({"ok":True})
@login_required
@require_http_methods(["POST","DELETE"])
def like(request,post_id):
    item=Post.objects.select_related("profile").filter(pk=post_id).first()
    if not item or not can_view(item.profile,request.user):raise Http404
    if request.method=="DELETE":PostLike.objects.filter(post=item,profile=me(request)).delete();return data({"liked":False})
    PostLike.objects.get_or_create(post=item,profile=me(request));return data({"liked":True},201)
@login_required
@require_http_methods(["GET","POST"])
def watches(request):
    if request.method=="GET": return data([watch_json(x) for x in WatchItem.objects.filter(profile=me(request))])
    value=body(request) or {}
    try: fields=watch_values(value)
    except ValueError as exc:return error("invalid_watch",str(exc))
    return idempotent(request,value,201,lambda:watch_json(WatchItem.objects.create(profile=me(request),**fields)))
@login_required
@require_http_methods(["GET","PATCH","DELETE"])
def watch(request,item_id):
    item=WatchItem.objects.filter(pk=item_id,profile=me(request)).first()
    if not item: raise Http404
    if request.method=="DELETE":item.delete();return data({"ok":True})
    if request.method=="PATCH":
        try: fields=watch_values(body(request),item)
        except ValueError as exc:return error("invalid_watch",str(exc))
        for key,value in fields.items(): setattr(item,key,value)
        item.save()
    result=watch_json(item)
    result["photos"]=[{"id":photo.id,"url":f"/api/v1/watch-photos/{photo.id}"} for photo in item.photos.all()]
    return data(result)
@login_required
@require_http_methods(["POST"])
def photo_upload(request,item_id):
    upload=request.FILES.get("photo")
    item=WatchItem.objects.filter(pk=item_id,profile=me(request)).first()
    if not item:raise Http404
    if not upload:return error("missing_photo","Choose an image to upload.")
    try:upload=validate_photo(upload)
    except Exception:return error("invalid_photo","Use a JPEG, PNG, or WebP image up to 5 MiB.")
    original=upload.read();upload.seek(0)
    value={"watch":item_id,"size":upload.size,"contentDigest":__import__("hashlib").sha256(original).hexdigest(),"contentType":upload.content_type}
    def create():
        with transaction.atomic():
            locked=WatchItem.objects.select_for_update().get(pk=item.id)
            if locked.photos.count()>=5: raise ValueError("photo_limit")
            photo=WatchPhoto.objects.create(watch=locked,file=upload)
            AuditEvent.objects.create(actor=me(request),action="watch_photo_uploaded",target_type="WatchPhoto",target_id=str(photo.id))
            return {"id":photo.id}
    try:return idempotent(request,value,201,create)
    except IdempotencyConflict:
        return error("idempotency_conflict", "This Idempotency-Key was used for a different request.",409)
    except ValueError as exc:
        return error("photo_limit", "A watch may have at most five photos.",409)
@require_http_methods(["GET","DELETE"])
def photo(request,item_id):
    item=WatchPhoto.objects.select_related("watch__profile").filter(pk=item_id).first()
    if not item or not can_view_watch(item.watch,request.user):raise Http404
    if request.method=="DELETE":
        if not request.user.is_authenticated:raise Http404
        if item.watch.profile_id!=me(request).id:raise Http404
        item.file.delete(save=False);item.delete();return data({"ok":True})
    kind=mimetypes.guess_type(item.file.name)[0] or "application/octet-stream"
    response=FileResponse(item.file.open("rb"),content_type=kind)
    response["X-Content-Type-Options"]="nosniff"
    return response
@login_required
@require_http_methods(["GET","POST"])
def listings(request):
    if request.method=="GET":
        items=Listing.objects.select_related("watch","watch__profile","seller").filter(status=Listing.ACTIVE)
        brand=str(request.GET.get("brand", "")).strip()[:80]
        if brand: items=items.filter(watch__brand__icontains=brand)
        try:
            if request.GET.get("minPrice"): items=items.filter(asking_price__gte=Decimal(request.GET["minPrice"]))
            if request.GET.get("maxPrice"): items=items.filter(asking_price__lte=Decimal(request.GET["maxPrice"]))
        except InvalidOperation:return error("invalid_price_filter","Price filters must be numeric.")
        return data([listing_json(x) for x in page([item for item in items if can_view_watch(item.watch,request.user)],request)])
    value=body(request) or {}
    try: price=Decimal(str(value.get("askingPrice")))
    except InvalidOperation:return error("invalid_price","Enter a positive price.")
    if price<=0:return error("invalid_price","Enter a positive price.")
    try:return idempotent(request,value,201,lambda:listing_json(create_listing(me(request),value.get("watchId"),price,str(value.get("conditionDisclosure", "")),str(value.get("aftermarketDisclosure", "")))))
    except ListingExists as exc:return error("listing_exists",str(exc),409)
    except ValueError as exc:return error("invalid_listing",str(exc))
@login_required
@require_http_methods(["GET","PATCH"])
def listing(request,item_id):
    item=Listing.objects.select_related("watch","seller").filter(pk=item_id).first()
    if not item or not can_view_watch(item.watch,request.user):raise Http404
    if request.method=="PATCH":
        if item.seller_id!=me(request).id:return error("forbidden","You cannot update this listing.",403)
        value=body(request) or {}
        if "askingPrice" in value:
            try:item.asking_price=Decimal(str(value["askingPrice"]))
            except InvalidOperation:return error("invalid_price","Enter a positive price.")
            if item.asking_price<=0:return error("invalid_price","Enter a positive price.")
        for field,key in (("condition_disclosure","conditionDisclosure"),("aftermarket_disclosure","aftermarketDisclosure")):
            if key in value:setattr(item,field,str(value[key])[:500])
        item.save()
    return data(listing_json(item))
@login_required
@require_http_methods(["GET","POST"])
def offers(request,listing_id):
    listing=Listing.objects.select_related("watch","seller").filter(pk=listing_id,status=Listing.ACTIVE).first()
    if not listing or not can_view_watch(listing.watch,request.user):raise Http404
    if request.method=="GET":
        profile=me(request)
        return data([{"id":item.id,"amount":str(item.amount),"status":item.status,"message":item.message,"expiresAt":item.expires_at.isoformat(),"direction":item.direction,"recipient":item.recipient.username if item.recipient else None} for item in Offer.objects.filter(listing=listing,recipient=profile)])
    if blocked:=limited(request,"offers"):return blocked
    value=body(request) or {}
    try: amount=Decimal(str(value.get("amount")))
    except InvalidOperation:return error("invalid_offer","Enter a positive offer.")
    if amount<=0 or listing.seller_id==me(request).id:return error("invalid_offer","Offer is not allowed.")
    def create_offer():
        profile=me(request)
        item=Offer.objects.create(listing=listing,buyer=profile,proposer=profile,recipient=listing.seller,direction="BUYER_TO_SELLER",amount=amount,message=str(value.get("message", ""))[:500],expires_at=timezone.now()+timedelta(hours=24))
        Notification.objects.create(profile=listing.seller,kind="new_offer",body="You received a local demo offer.")
        AuditEvent.objects.create(actor=profile,action="offer_created",target_type="Offer",target_id=str(item.id))
        return {"id":item.id,"status":item.status,"expiresAt":item.expires_at.isoformat()}
    return idempotent(request,value,201,create_offer)
@login_required
@require_http_methods(["POST"])
def offer_action(request,offer_id,action):
    offer=Offer.objects.filter(pk=offer_id).first()
    if not offer:raise Http404
    if action not in {"accept","decline","counter"}:return error("unsupported_action","That offer action is not supported.",400)
    if action=="accept":
        try:return idempotent(request,{"offer":offer_id,"action":action,**(body(request) or {})},200,lambda:({"transactionId":(item:=accept_offer(offer,me(request))).id,"status":item.status}))
        except ValueError as exc:return error("invalid_transition",str(exc))
    if offer.recipient_id!=me(request).id:return error("forbidden","You cannot change this offer.",403)
    value={"offer":offer_id,"action":action,**(body(request) or {})}
    if action=="counter":
        try: amount=Decimal(str(value.get("amount")))
        except InvalidOperation:return error("invalid_offer","Enter a positive counteroffer.")
        if amount<=0:return error("invalid_offer","Enter a positive counteroffer.")
        try:return idempotent(request,value,201,lambda:({"id":(item:=counter_offer(offer,me(request),amount,value.get("message", ""))).id,"status":item.status,"expiresAt":item.expires_at.isoformat()}))
        except ValueError as exc:return error("invalid_transition",str(exc))
    try:return idempotent(request,value,200,lambda:({"status":decline_offer(offer,me(request)).status}))
    except ValueError as exc:return error("invalid_transition",str(exc))
@login_required
@require_http_methods(["GET"])
def transactions(request):
    p=me(request);return data([{"id":x.id,"status":x.status,"listing":x.listing_id} for x in MarketplaceTransaction.objects.filter(Q(buyer=p)|Q(seller=p))])
@login_required
@require_http_methods(["POST"])
def transaction_action(request,item_id,action):
    item=MarketplaceTransaction.objects.filter(pk=item_id).first()
    profile=me(request)
    if not item or (profile not in (item.buyer,item.seller) and not (action=="cancel-admin" and request.user.is_staff)):raise Http404
    value={"transaction":item_id,"action":action,**(body(request) or {})}
    try:
        if action=="complete-due":result=idempotent(request,value,200,lambda:({"status":complete_due_inspection(item).status}))
        else:result=idempotent(request,value,200,lambda:({"status":transition(item,action,profile,str(value.get("trackingNumber", ""))).status}))
        return result
    except ValueError as exc:
        code="tracking_required" if "Tracking is required" in str(exc) else "invalid_transition"
        return error(code,str(exc))
@login_required
@require_http_methods(["GET"])
def transaction_detail(request,item_id):
    item=MarketplaceTransaction.objects.filter(pk=item_id).first()
    if not item or me(request) not in (item.buyer,item.seller):raise Http404
    actor="buyer" if me(request)==item.buyer else "seller"
    actions=[]
    if item.status==MarketplaceTransaction.PAYMENT_PENDING_DEMO and actor=="buyer": actions.append("demo-payment-confirm")
    if item.status==MarketplaceTransaction.FUNDS_CONFIRMED_DEMO and actor=="seller": actions.append("mark-shipped")
    if item.status==MarketplaceTransaction.SHIPPED_DEMO and actor=="buyer": actions.append("demo-delivery-confirm")
    if item.status==MarketplaceTransaction.INSPECTION_DEMO and actor=="buyer": actions.extend(["complete","dispute"])
    elif item.status not in {MarketplaceTransaction.COMPLETED_DEMO,MarketplaceTransaction.DISPUTED_DEMO,MarketplaceTransaction.CANCELLED_ADMIN}: actions.append("dispute")
    if request.user.is_staff:actions.append("cancel-admin")
    return data({"id":item.id,"status":item.status,"nonBinding":True,"fundsMove":False,"actorRole":actor,"trackingNumber":item.tracking_number,"inspectionDeadline":item.inspection_deadline.isoformat() if item.inspection_deadline else None,"providerResult":item.provider_result,"availableActions":actions})
@login_required
@require_http_methods(["POST"])
def review(request,item_id):
    item=MarketplaceTransaction.objects.filter(pk=item_id).first(); profile=me(request)
    if not item or profile not in (item.buyer,item.seller):raise Http404
    value=body(request) or {}
    if item.status!=MarketplaceTransaction.COMPLETED_DEMO or value.get("authorId") not in (None,profile.id):return error("review_not_eligible","Reviews require a completed demo transaction.")
    try:rating=int(value.get("rating"))
    except (TypeError,ValueError):rating=0
    if rating not in range(1,6):return error("invalid_review","Rating must be between one and five.")
    reviewee=item.seller if profile==item.buyer else item.buyer
    def create():
        if Review.objects.filter(transaction=item,author=profile).exists(): raise ValueError("duplicate_review")
        result=Review.objects.create(transaction=item,author=profile,reviewee=reviewee,rating=rating,body=str(value.get("body", ""))[:1000])
        Notification.objects.create(profile=reviewee,kind="review",body="A demo transaction review was submitted.")
        return {"id":result.id}
    try:return idempotent(request,value,201,create)
    except ValueError as exc:return error("duplicate_review" if str(exc)=="duplicate_review" else "idempotency_conflict", "You already reviewed this transaction." if str(exc)=="duplicate_review" else "This Idempotency-Key was used for a different request.",409)
@login_required
@require_http_methods(["GET"])
def notifications(request):
    return data([{"id":x.id,"kind":x.kind,"body":x.body,"read":x.is_read} for x in Notification.objects.filter(profile=me(request)).order_by("-created_at")])
@login_required
@require_http_methods(["POST"])
def notification_read(request,item_id):
    item=Notification.objects.filter(pk=item_id,profile=me(request)).first()
    if not item:raise Http404
    item.is_read=True;item.save(update_fields=["is_read"]);return data({"read":True})
@login_required
@require_http_methods(["POST"])
def report(request):
    if blocked:=limited(request,"reports"):return blocked
    value=body(request) or {}; reason=str(value.get("reason","")).strip()
    if not reason:return error("invalid_report","A report reason is required.")
    def create():
        item=Report.objects.create(reporter=me(request),reason=reason[:100],details=str(value.get("details", ""))[:1500],target_type=str(value.get("targetType", ""))[:40],target_id=str(value.get("targetId", ""))[:60],category=str(value.get("category", "OTHER"))[:60]);AuditEvent.objects.create(actor=me(request),action="report_created",target_type="Report",target_id=str(item.id));return {"id":item.id,"status":item.status}
    return idempotent(request,value,201,create)

@login_required
@require_http_methods(["POST"])
def resolve_report(request,item_id):
    if not request.user.is_staff:return error("forbidden","Local moderation access is required.",403)
    item=Report.objects.filter(pk=item_id).first()
    if not item:raise Http404
    value=body(request) or {}
    status=str(value.get("status", "RESOLVED"))
    if status not in {"RESOLVED", "DISMISSED"}:return error("invalid_report_status","Choose RESOLVED or DISMISSED.")
    item.status=status;item.resolution=str(value.get("resolution", ""))[:1000];item.save(update_fields=["status","resolution"])
    AuditEvent.objects.create(actor=me(request),action="report_moderated",target_type="Report",target_id=str(item.id))
    return data({"id":item.id,"status":item.status})
