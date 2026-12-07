/* HomePresence floor plan card – one ES module, no build step. Served by the integration itself.
 * Lit is bundled between the markers below (tools/vendor_lit.sh); everything after them is the card. */
// --- lit 3.3.3 (Copyright Google LLC, BSD-3-Clause) – vendored by tools/vendor_lit.sh, do not edit ---
var __hpLit=(()=>{var L=Object.defineProperty;var mt=Object.getOwnPropertyDescriptor;var At=Object.getOwnPropertyNames;var gt=Object.prototype.hasOwnProperty;var yt=(r,t)=>{for(var e in t)L(r,e,{get:t[e],enumerable:!0})},vt=(r,t,e,s)=>{if(t&&typeof t=="object"||typeof t=="function")for(let i of At(t))!gt.call(r,i)&&i!==e&&L(r,i,{get:()=>t[i],enumerable:!(s=mt(t,i))||s.enumerable});return r};var St=r=>vt(L({},"__esModule",{value:!0}),r);var Lt={};yt(Lt,{LitElement:()=>m,css:()=>D,html:()=>ut,nothing:()=>l,svg:()=>$t});var M=globalThis,N=M.ShadowRoot&&(M.ShadyCSS===void 0||M.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,k=Symbol(),Q=new WeakMap,b=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==k)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(N&&t===void 0){let s=e!==void 0&&e.length===1;s&&(t=Q.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&Q.set(e,t))}return t}toString(){return this.cssText}},X=r=>new b(typeof r=="string"?r:r+"",void 0,k),D=(r,...t)=>{let e=r.length===1?r[0]:t.reduce((s,i,o)=>s+(n=>{if(n._$cssResult$===!0)return n.cssText;if(typeof n=="number")return n;throw Error("Value passed to 'css' function must be a 'css' function result: "+n+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+r[o+1],r[0]);return new b(e,r,k)},Y=(r,t)=>{if(N)r.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let s=document.createElement("style"),i=M.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=e.cssText,r.appendChild(s)}},j=N?r=>r:r=>r instanceof CSSStyleSheet?(t=>{let e="";for(let s of t.cssRules)e+=s.cssText;return X(e)})(r):r;var{is:Et,defineProperty:bt,getOwnPropertyDescriptor:Ct,getOwnPropertyNames:wt,getOwnPropertySymbols:xt,getPrototypeOf:Pt}=Object,T=globalThis,tt=T.trustedTypes,Ut=tt?tt.emptyScript:"",Ot=T.reactiveElementPolyfillSupport,C=(r,t)=>r,B={toAttribute(r,t){switch(t){case Boolean:r=r?Ut:null;break;case Object:case Array:r=r==null?r:JSON.stringify(r)}return r},fromAttribute(r,t){let e=r;switch(t){case Boolean:e=r!==null;break;case Number:e=r===null?null:Number(r);break;case Object:case Array:try{e=JSON.parse(r)}catch{e=null}}return e}},st=(r,t)=>!Et(r,t),et={attribute:!0,type:String,converter:B,reflect:!1,useDefault:!1,hasChanged:st};Symbol.metadata??=Symbol("metadata"),T.litPropertyMetadata??=new WeakMap;var $=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=et){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);i!==void 0&&bt(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:o}=Ct(this.prototype,t)??{get(){return this[e]},set(n){this[e]=n}};return{get:i,set(n){let c=i?.call(this);o?.call(this,n),this.requestUpdate(t,c,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??et}static _$Ei(){if(this.hasOwnProperty(C("elementProperties")))return;let t=Pt(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(C("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(C("properties"))){let e=this.properties,s=[...wt(e),...xt(e)];for(let i of s)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[s,i]of e)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[e,s]of this.elementProperties){let i=this._$Eu(e,s);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let s=new Set(t.flat(1/0).reverse());for(let i of s)e.unshift(j(i))}else t!==void 0&&e.push(j(t));return e}static _$Eu(t,e){let s=e.attribute;return s===!1?void 0:typeof s=="string"?s:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return Y(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(i!==void 0&&s.reflect===!0){let o=(s.converter?.toAttribute!==void 0?s.converter:B).toAttribute(e,s.type);this._$Em=t,o==null?this.removeAttribute(i):this.setAttribute(i,o),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let o=s.getPropertyOptions(i),n=typeof o.converter=="function"?{fromAttribute:o.converter}:o.converter?.fromAttribute!==void 0?o.converter:B;this._$Em=i;let c=n.fromAttribute(e,o.type);this[i]=c??this._$Ej?.get(i)??c,this._$Em=null}}requestUpdate(t,e,s,i=!1,o){if(t!==void 0){let n=this.constructor;if(i===!1&&(o=this[t]),s??=n.getPropertyOptions(t),!((s.hasChanged??st)(o,e)||s.useDefault&&s.reflect&&o===this._$Ej?.get(t)&&!this.hasAttribute(n._$Eu(t,s))))return;this.C(t,e,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:o},n){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,n??e??this[t]),o!==!0||n!==void 0)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,o]of this._$Ep)this[i]=o;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,o]of s){let{wrapped:n}=o,c=this[i];n!==!0||this._$AL.has(i)||c===void 0||this.C(i,void 0,o,c)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(e)):this._$EM()}catch(s){throw t=!1,this._$EM(),s}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};$.elementStyles=[],$.shadowRootOptions={mode:"open"},$[C("elementProperties")]=new Map,$[C("finalized")]=new Map,Ot?.({ReactiveElement:$}),(T.reactiveElementVersions??=[]).push("2.1.2");var F=globalThis,it=r=>r,R=F.trustedTypes,rt=R?R.createPolicy("lit-html",{createHTML:r=>r}):void 0,ct="$lit$",f=`lit$${Math.random().toFixed(9).slice(2)}$`,pt="?"+f,Ht=`<${pt}>`,y=document,x=()=>y.createComment(""),P=r=>r===null||typeof r!="object"&&typeof r!="function",J=Array.isArray,Mt=r=>J(r)||typeof r?.[Symbol.iterator]=="function",z=`[ 	
\f\r]`,w=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,ot=/-->/g,nt=/>/g,A=RegExp(`>|${z}(?:([^\\s"'>=/]+)(${z}*=${z}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),ht=/'/g,at=/"/g,dt=/^(?:script|style|textarea|title)$/i,Z=r=>(t,...e)=>({_$litType$:r,strings:t,values:e}),ut=Z(1),$t=Z(2),It=Z(3),v=Symbol.for("lit-noChange"),l=Symbol.for("lit-nothing"),lt=new WeakMap,g=y.createTreeWalker(y,129);function _t(r,t){if(!J(r)||!r.hasOwnProperty("raw"))throw Error("invalid template strings array");return rt!==void 0?rt.createHTML(t):t}var Nt=(r,t)=>{let e=r.length-1,s=[],i,o=t===2?"<svg>":t===3?"<math>":"",n=w;for(let c=0;c<e;c++){let h=r[c],p,d,a=-1,u=0;for(;u<h.length&&(n.lastIndex=u,d=n.exec(h),d!==null);)u=n.lastIndex,n===w?d[1]==="!--"?n=ot:d[1]!==void 0?n=nt:d[2]!==void 0?(dt.test(d[2])&&(i=RegExp("</"+d[2],"g")),n=A):d[3]!==void 0&&(n=A):n===A?d[0]===">"?(n=i??w,a=-1):d[1]===void 0?a=-2:(a=n.lastIndex-d[2].length,p=d[1],n=d[3]===void 0?A:d[3]==='"'?at:ht):n===at||n===ht?n=A:n===ot||n===nt?n=w:(n=A,i=void 0);let _=n===A&&r[c+1].startsWith("/>")?" ":"";o+=n===w?h+Ht:a>=0?(s.push(p),h.slice(0,a)+ct+h.slice(a)+f+_):h+f+(a===-2?c:_)}return[_t(r,o+(r[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),s]},U=class r{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let o=0,n=0,c=t.length-1,h=this.parts,[p,d]=Nt(t,e);if(this.el=r.createElement(p,s),g.currentNode=this.el.content,e===2||e===3){let a=this.el.content.firstChild;a.replaceWith(...a.childNodes)}for(;(i=g.nextNode())!==null&&h.length<c;){if(i.nodeType===1){if(i.hasAttributes())for(let a of i.getAttributeNames())if(a.endsWith(ct)){let u=d[n++],_=i.getAttribute(a).split(f),H=/([.?@])?(.*)/.exec(u);h.push({type:1,index:o,name:H[2],strings:_,ctor:H[1]==="."?V:H[1]==="?"?W:H[1]==="@"?q:E}),i.removeAttribute(a)}else a.startsWith(f)&&(h.push({type:6,index:o}),i.removeAttribute(a));if(dt.test(i.tagName)){let a=i.textContent.split(f),u=a.length-1;if(u>0){i.textContent=R?R.emptyScript:"";for(let _=0;_<u;_++)i.append(a[_],x()),g.nextNode(),h.push({type:2,index:++o});i.append(a[u],x())}}}else if(i.nodeType===8)if(i.data===pt)h.push({type:2,index:o});else{let a=-1;for(;(a=i.data.indexOf(f,a+1))!==-1;)h.push({type:7,index:o}),a+=f.length-1}o++}}static createElement(t,e){let s=y.createElement("template");return s.innerHTML=t,s}};function S(r,t,e=r,s){if(t===v)return t;let i=s!==void 0?e._$Co?.[s]:e._$Cl,o=P(t)?void 0:t._$litDirective$;return i?.constructor!==o&&(i?._$AO?.(!1),o===void 0?i=void 0:(i=new o(r),i._$AT(r,e,s)),s!==void 0?(e._$Co??=[])[s]=i:e._$Cl=i),i!==void 0&&(t=S(r,i._$AS(r,t.values),i,s)),t}var I=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??y).importNode(e,!0);g.currentNode=i;let o=g.nextNode(),n=0,c=0,h=s[0];for(;h!==void 0;){if(n===h.index){let p;h.type===2?p=new O(o,o.nextSibling,this,t):h.type===1?p=new h.ctor(o,h.name,h.strings,this,t):h.type===6&&(p=new K(o,this,t)),this._$AV.push(p),h=s[++c]}n!==h?.index&&(o=g.nextNode(),n++)}return g.currentNode=y,i}p(t){let e=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}},O=class r{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=l,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=S(this,t,e),P(t)?t===l||t==null||t===""?(this._$AH!==l&&this._$AR(),this._$AH=l):t!==this._$AH&&t!==v&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):Mt(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==l&&P(this._$AH)?this._$AA.nextSibling.data=t:this.T(y.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i=typeof s=="number"?this._$AC(t):(s.el===void 0&&(s.el=U.createElement(_t(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let o=new I(i,this),n=o.u(this.options);o.p(e),this.T(n),this._$AH=o}}_$AC(t){let e=lt.get(t.strings);return e===void 0&&lt.set(t.strings,e=new U(t)),e}k(t){J(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let o of t)i===e.length?e.push(s=new r(this.O(x()),this.O(x()),this,this.options)):s=e[i],s._$AI(o),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let s=it(t).nextSibling;it(t).remove(),t=s}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},E=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,o){this.type=1,this._$AH=l,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=o,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=l}_$AI(t,e=this,s,i){let o=this.strings,n=!1;if(o===void 0)t=S(this,t,e,0),n=!P(t)||t!==this._$AH&&t!==v,n&&(this._$AH=t);else{let c=t,h,p;for(t=o[0],h=0;h<o.length-1;h++)p=S(this,c[s+h],e,h),p===v&&(p=this._$AH[h]),n||=!P(p)||p!==this._$AH[h],p===l?t=l:t!==l&&(t+=(p??"")+o[h+1]),this._$AH[h]=p}n&&!i&&this.j(t)}j(t){t===l?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},V=class extends E{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===l?void 0:t}},W=class extends E{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==l)}},q=class extends E{constructor(t,e,s,i,o){super(t,e,s,i,o),this.type=5}_$AI(t,e=this){if((t=S(this,t,e,0)??l)===v)return;let s=this._$AH,i=t===l&&s!==l||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,o=t!==l&&(s===l||i);i&&this.element.removeEventListener(this.name,this,s),o&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},K=class{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){S(this,t)}};var Tt=F.litHtmlPolyfillSupport;Tt?.(U,O),(F.litHtmlVersions??=[]).push("3.3.3");var ft=(r,t,e)=>{let s=e?.renderBefore??t,i=s._$litPart$;if(i===void 0){let o=e?.renderBefore??null;s._$litPart$=i=new O(t.insertBefore(x(),o),o,void 0,e??{})}return i._$AI(r),i};var G=globalThis,m=class extends ${constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=ft(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return v}};m._$litElement$=!0,m.finalized=!0,G.litElementHydrateSupport?.({LitElement:m});var Rt=G.litElementPolyfillSupport;Rt?.({LitElement:m});(G.litElementVersions??=[]).push("4.2.2");return St(Lt);})();
// --- end lit ---

const { LitElement, html, css, svg, nothing } = __hpLit;

const NO_FLOOR = "_none";
const UPLOAD_URL = "/api/homepresence/plan_image";
const EXAMPLE_URL = "/homepresence_files/homepresence-floorplan-example.svg";
const WS = "homepresence/map";
const CARD = "homepresence-floor-card";
const MIN_EXTENT = { w: 20, h: 12 };
const DEFAULT_GAP = 0.15; // inner wall between two rooms, metres

// ------------------------------------------------------------------------------------------------ texts
// English only for now: the other texts (de) are kept for when the whole integration becomes multilingual.
const LANGUAGES = ["en"];
const TEXT = {
  en: {
    loading: "Loading floor plan …",
    no_plan: "No floor plan for this floor yet.",
    edit: "Edit",
    save: "Save",
    cancel: "Cancel",
    delete_floor: "Delete plan",
    confirm_delete: "Delete the plan of this floor?",
    confirm_discard: "Discard unsaved changes?",
    saved: "Saved as version {rev}.",
    history: "Versions",
    no_versions: "No versions yet – every save adds one.",
    version: "Version",
    current: "current",
    deleted: "deleted",
    load: "Load",
    v_areas: "Areas",
    v_pins: "Devices",
    loaded: "Version {rev} loaded – Save makes it the current plan again.",
    floor: "Floor",
    no_floor: "Without floor",
    grid: "Grid",
    room_gap: "Inner walls",
    even_gaps: "Even gaps",
    evened: "{n} gaps set to {gap} m.",
    no_overlap: "Rooms of different areas cannot overlap.",
    tool: "Tool",
    t_select: "Select",
    t_outline: "Outer wall",
    t_rect: "Area",
    t_away: "Away zone",
    area: "Area",
    other_areas: "Other floors",
    hint_select: "Tap a rectangle to select it; drag it or its corners. Drag the corners of the wall.",
    hint_outline: "Tap to add corners of the outer wall. Tap the first corner to finish.",
    hint_rect:
      "Drag a rectangle for the chosen area – several of one area become one room (L shape). Drag the selected one or its corners to adjust it.",
    t_scale: "Scale",
    hint_scale:
      "Draw a line along something you know – e.g. a wall of a room – then enter its real length. The whole plan is resized.",
    line: "Line",
    real_length: "Real length",
    apply: "Apply",
    scaled: "Plan resized ×{f}.",
    hint_away: "Drag the rectangle where people who are away are shown (outside the house).",
    undo_point: "Remove last corner",
    clear_outline: "Clear wall",
    selected: "Selected",
    outdoor: "Outdoor",
    remove: "Remove",
    background: "Background image",
    bg_url: "or path (/local/…)",
    upload_bg: "Upload image…",
    uploading: "Uploading …",
    bg_failed: "The background image could not be loaded.",
    import_svg: "Import SVG floor plan",
    import_hint:
      "An SVG in the HomePresence format brings the outer wall, the rooms and the scale. Rooms named like your areas are assigned automatically.",
    example: "Download the example SVG (with instructions for an AI assistant)",
    import_choose: "Choose SVG file…",
    import_found: "{rooms} rooms found, {matched} assigned to an area. Scale: {scale}.",
    import_room: "Room in the SVG",
    skip: "– skip –",
    import_outline: "Replace the outer wall",
    import_bg: "Use the SVG as background",
    import_apply: "Import",
    imported: "Imported {rooms} rooms. Check the plan, then save.",
    import_none: "No HomePresence data in this SVG (data-hp=\"room\" …) – see the example.",
    approx: "not rectangular – imported as its bounding box",
    bg_scale: "m per 100 px",
    bg_opacity: "Opacity",
    rotate: "Rotate 90°",
    away: "Away",
    unsaved: "unsaved",
    drawn: "drawn",
    t_place: "Devices",
    hint_place: "Drag a device onto the plan – or tap it, then tap the plan. Windows and doors snap to the nearest wall.",
    armed: "Now tap the plan to place it.",
    all_areas: "All areas",
    search: "Search …",
    f_all: "All",
    f_light: "Lights",
    f_opening: "Windows & doors",
    f_climate: "Climate",
    f_media: "Media",
    f_sensor: "Sensors",
    f_other: "Other",
    placed: "placed",
    no_entities: "No devices.",
    unpin: "Remove from plan",
    on_wall: "on the wall",
    v_lights: "Lights",
    v_opening: "Windows & doors",
    v_climate: "Climate",
    v_media: "Media",
    v_persons: "Persons",
    v_devices: "Tracked devices",
    v_alarm: "Alarm",
    v_scanners: "BT scanners",
    v_sensor: "Other sensors",
    lights_off: "Lights off",
    lights_off_title: "Lights off where nobody is",
    lights_off_will: "These lights go off:",
    lights_off_none: "No light can go off – every area with lights on is occupied or not known to be empty.",
    lights_off_stay: "Stay on:",
    lights_off_go: "Turn off {n}",
    lights_off_done: "{n} lights turned off.",
    r_occupied: "somebody is there",
    r_motion: "recent motion",
    r_unknown: "presence unknown",
    r_outdoor: "outdoor",
    r_excluded: "excluded",
    r_label: "keep-on label",
    unknown: "unknown",
    home: "home",
    arriving: "arriving",
    leaving: "leaving",
    away_state: "away",
    guests: "{n} guests",
    probability: "Probability",
    confidence: "Confidence",
    sources: "Sources",
    devices: "Devices",
    more_info: "More info",
    close: "Close",
    not_loaded: "HomePresence is not running – persons are not shown.",
    m_away: "Away",
    m_home: "Home",
    m_night: "Night",
    m_vacation: "Vacation",
    m_custom_bypass: "Custom",
    m_always_on: "Always on",
    alarm_disarmed: "disarmed",
    calibrate: "Calibrate",
    device: "Device",
    seconds: "Seconds",
    done: "Done",
    no_devices: "No tracked devices – HomePresence finds them from the persons' trackers.",
    hint_calib:
      "Put the device at a spot and step away, then tap that spot on the plan. Record a few spots per room – rooms without samples keep Bermuda's room.",
    recording: "Recording … {left} s left · {n} scanners hear it",
    sample_saved: "Sample saved in {area} ({n} scanners).",
    samples_count: "{n} samples on this floor",
    no_samples: "no samples yet",
    scanners: "scanners",
    delete_sample: "Delete sample",
    layers: "Layers",
    retry: "Retry",
    draw_plan: "Draw floor plan",
    no_plan_user: "No floor plan for this floor yet – an administrator can draw one.",
  },
  de: {
    loading: "Grundriss wird geladen …",
    no_plan: "Für dieses Stockwerk gibt es noch keinen Grundriss.",
    edit: "Bearbeiten",
    save: "Speichern",
    cancel: "Abbrechen",
    delete_floor: "Grundriss löschen",
    confirm_delete: "Den Grundriss dieses Stockwerks löschen?",
    confirm_discard: "Ungespeicherte Änderungen verwerfen?",
    saved: "Als Version {rev} gespeichert.",
    history: "Versionen",
    no_versions: "Noch keine Versionen – jedes Speichern legt eine an.",
    version: "Version",
    current: "aktuell",
    deleted: "gelöscht",
    load: "Laden",
    v_areas: "Bereiche",
    v_pins: "Geräte",
    loaded: "Version {rev} geladen – Speichern macht sie wieder zum aktuellen Plan.",
    floor: "Stockwerk",
    no_floor: "Ohne Stockwerk",
    grid: "Raster",
    room_gap: "Innenwände",
    even_gaps: "Abstände angleichen",
    evened: "{n} Abstände auf {gap} m gesetzt.",
    no_overlap: "Räume verschiedener Bereiche können sich nicht überlappen.",
    tool: "Werkzeug",
    t_select: "Auswahl",
    t_outline: "Aussenwand",
    t_rect: "Bereich",
    t_away: "Away-Zone",
    area: "Bereich",
    other_areas: "Andere Stockwerke",
    hint_select: "Rechteck antippen zum Auswählen; verschieben oder an den Ecken ziehen. Wand-Ecken lassen sich ziehen.",
    hint_outline: "Tippen setzt Ecken der Aussenwand. Erste Ecke antippen schliesst sie.",
    hint_rect:
      "Rechteck für den gewählten Bereich aufziehen – mehrere eines Bereichs werden ein Raum (L-Form). Das gewählte verschieben oder an den Ecken anpassen.",
    t_scale: "Massstab",
    hint_scale:
      "Eine Linie entlang einer bekannten Strecke ziehen – z. B. einer Raumwand – und ihre echte Länge eingeben. Der ganze Plan wird umgerechnet.",
    line: "Linie",
    real_length: "Echte Länge",
    apply: "Anwenden",
    scaled: "Plan umgerechnet ×{f}.",
    hint_away: "Rechteck aufziehen, in dem Abwesende erscheinen (ausserhalb des Hauses).",
    undo_point: "Letzte Ecke entfernen",
    clear_outline: "Wand löschen",
    selected: "Ausgewählt",
    outdoor: "Aussen",
    remove: "Entfernen",
    background: "Hintergrundbild",
    bg_url: "oder Pfad (/local/…)",
    upload_bg: "Bild hochladen…",
    uploading: "Wird hochgeladen …",
    bg_failed: "Das Hintergrundbild konnte nicht geladen werden.",
    import_svg: "SVG-Grundriss importieren",
    import_hint:
      "Ein SVG im HomePresence-Format bringt Aussenwand, Räume und Massstab mit. Räume mit dem Namen eines Bereichs werden automatisch zugeordnet.",
    example: "Muster-SVG herunterladen (mit Anleitung für einen KI-Assistenten)",
    import_choose: "SVG-Datei wählen…",
    import_found: "{rooms} Räume gefunden, {matched} einem Bereich zugeordnet. Massstab: {scale}.",
    import_room: "Raum im SVG",
    skip: "– überspringen –",
    import_outline: "Aussenwand ersetzen",
    import_bg: "SVG als Hintergrund verwenden",
    import_apply: "Importieren",
    imported: "{rooms} Räume importiert. Plan prüfen, dann speichern.",
    import_none: "Keine HomePresence-Daten in diesem SVG (data-hp=\"room\" …) – siehe Muster.",
    approx: "nicht rechteckig – als umgebendes Rechteck übernommen",
    bg_scale: "m pro 100 px",
    bg_opacity: "Deckkraft",
    rotate: "90° drehen",
    away: "Weg",
    unsaved: "nicht gespeichert",
    drawn: "gezeichnet",
    t_place: "Geräte",
    hint_place: "Gerät auf die Karte ziehen – oder antippen und dann auf die Karte tippen. Fenster und Türen rasten an der nächsten Wand ein.",
    armed: "Jetzt auf die Karte tippen, um es zu platzieren.",
    all_areas: "Alle Bereiche",
    search: "Suchen …",
    f_all: "Alle",
    f_light: "Licht",
    f_opening: "Fenster & Türen",
    f_climate: "Klima",
    f_media: "Medien",
    f_sensor: "Sensoren",
    f_other: "Sonstige",
    placed: "platziert",
    no_entities: "Keine Geräte.",
    unpin: "Von der Karte entfernen",
    on_wall: "an der Wand",
    v_lights: "Licht",
    v_opening: "Fenster & Türen",
    v_climate: "Klima",
    v_media: "Medien",
    v_persons: "Personen",
    v_devices: "Geräte",
    v_alarm: "Alarm",
    v_scanners: "BT-Scanner",
    v_sensor: "Andere Sensoren",
    lights_off: "Licht aus",
    lights_off_title: "Licht aus, wo niemand ist",
    lights_off_will: "Diese Lichter gehen aus:",
    lights_off_none: "Kein Licht kann aus – jeder Bereich mit Licht ist belegt oder nicht sicher leer.",
    lights_off_stay: "Bleiben an:",
    lights_off_go: "{n} ausschalten",
    lights_off_done: "{n} Lichter ausgeschaltet.",
    r_occupied: "jemand ist da",
    r_motion: "kürzlich Bewegung",
    r_unknown: "Anwesenheit unbekannt",
    r_outdoor: "aussen",
    r_excluded: "ausgenommen",
    r_label: "Label «anlassen»",
    unknown: "unbekannt",
    home: "zuhause",
    arriving: "kommt",
    leaving: "geht",
    away_state: "weg",
    guests: "{n} Gäste",
    probability: "Wahrscheinlichkeit",
    confidence: "Sicherheit",
    sources: "Quellen",
    devices: "Geräte",
    more_info: "Details",
    close: "Schliessen",
    not_loaded: "HomePresence läuft nicht – Personen werden nicht gezeigt.",
    m_away: "Abwesend",
    m_home: "Zuhause",
    m_night: "Nacht",
    m_vacation: "Ferien",
    m_custom_bypass: "Eigene",
    m_always_on: "Immer aktiv",
    alarm_disarmed: "unscharf",
    calibrate: "Kalibrieren",
    device: "Gerät",
    seconds: "Sekunden",
    done: "Fertig",
    no_devices: "Keine Geräte – HomePresence findet sie über die Tracker der Personen.",
    hint_calib:
      "Gerät an eine Stelle legen, weggehen, dann diese Stelle im Plan antippen. Pro Raum ein paar Stellen aufnehmen – Räume ohne Proben behalten den Raum von Bermuda.",
    recording: "Aufnahme … noch {left} s · {n} Scanner hören es",
    sample_saved: "Probe in {area} gespeichert ({n} Scanner).",
    samples_count: "{n} Proben auf diesem Stockwerk",
    no_samples: "noch keine Proben",
    scanners: "Scanner",
    delete_sample: "Probe löschen",
    layers: "Ebenen",
    retry: "Nochmals versuchen",
    draw_plan: "Grundriss zeichnen",
    no_plan_user: "Für dieses Stockwerk gibt es noch keinen Grundriss – ein Administrator kann ihn zeichnen.",
  },
};

// ------------------------------------------------------------------------------------------------ helpers
const r2 = (v) => Math.round(v * 100) / 100;
const clone = (o) => JSON.parse(JSON.stringify(o));
const emptyFloor = () => ({
  outline: [],
  background: { url: null, x: 0, y: 0, scale: 1, opacity: 0.4, rotation: 0 },
  areas: [],
  virtual_zones: [],
  pins: {},
  room_gap: DEFAULT_GAP,
});

// ------------------------------------------------------------------------------------------------ rooms side by side
// Rooms of different areas never overlap; their edges snap to the neighbour's edge one wall (room_gap) away, to
// edges in line with them and to the outer wall. Several rectangles of one area (L shape) may overlap.
const SNAP_M = 0.35;

/** Overlap, or closer than `gap` (a wall must fit between two rooms). */
const overlap = (a, b, gap = 0) => {
  const m = Math.max(0, gap - 0.005) - 1e-6;
  return Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x) > -m && Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y) > -m;
};

/** The first rectangle of another area that this one overlaps (or comes closer to than `gap`), if any. */
function overlapsOther(floor, areaId, r, gap = 0) {
  for (const a of floor.areas) {
    if (a.area_id === areaId) continue;
    for (const q of a.rects) if (overlap(r, q, gap)) return q;
  }
  return null;
}

/** Where an edge on `axis` ("x": a vertical edge) spanning lo..hi may snap. `side`: "start" (left/top) or "end". */
function edgeTargets(floor, areaId, axis, side, lo, hi, gap) {
  const out = [];
  for (const a of floor.areas) {
    if (a.area_id === areaId) continue;
    for (const q of a.rects) {
      const [s, e, plo, phi] = axis === "x" ? [q.x, q.x + q.w, q.y, q.y + q.h] : [q.y, q.y + q.h, q.x, q.x + q.w];
      out.push(side === "start" ? s : e); // in line
      if (Math.min(hi, phi) - Math.max(lo, plo) > -SNAP_M) out.push(side === "start" ? e + gap : s - gap); // facing
    }
  }
  const pts = floor.outline;
  for (let i = 0; i < pts.length; i++) {
    const [a, b] = [pts[i], pts[(i + 1) % pts.length]];
    if (axis === "x" && Math.abs(a[0] - b[0]) < 1e-6) out.push(a[0]);
    if (axis === "y" && Math.abs(a[1] - b[1]) < 1e-6) out.push(a[1]);
  }
  return out;
}

/** The nearest target within SNAP_M, else null. */
function nearest(v, targets) {
  let best = null;
  let dist = SNAP_M;
  for (const t of targets) {
    const d = Math.abs(t - v);
    if (d < dist) [best, dist] = [t, d];
  }
  return best;
}

/** Facing edges of rooms of different areas that are almost together (or overlap) get exactly one wall between them. */
function evenGaps(floor, gap) {
  const rects = floor.areas.flatMap((a) => a.rects.map((r) => ({ id: a.area_id, r })));
  const near = Math.max(0.6, gap * 3);
  let n = 0;
  for (const A of rects)
    for (const B of rects) {
      if (A.id === B.id) continue;
      const a = A.r;
      const b = B.r;
      // b to the right of a
      const dx = b.x - (a.x + a.w);
      if (Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y) > 0.2 && dx > -near && dx < near && b.x > a.x && Math.abs(dx - gap) > 0.005) {
        const half = (gap - dx) / 2;
        a.w = r2(a.w - half);
        b.x = r2(b.x + half);
        b.w = r2(b.w - half);
        n++;
      }
      // b below a
      const dy = b.y - (a.y + a.h);
      if (Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x) > 0.2 && dy > -near && dy < near && b.y > a.y && Math.abs(dy - gap) > 0.005) {
        const half = (gap - dy) / 2;
        a.h = r2(a.h - half);
        b.y = r2(b.y + half);
        b.h = r2(b.h - half);
        n++;
      }
    }
  return n;
}

function rectsOf(floor) {
  const out = [];
  floor.areas.forEach((a, gi) => a.rects.forEach((r, ri) => out.push({ group: "area", gi, ri, r })));
  floor.virtual_zones.forEach((z, gi) => z.rects.forEach((r, ri) => out.push({ group: "zone", gi, ri, r })));
  return out;
}

/** The background image on the plan: its size unturned (w, h), the turned box and the SVG transform. */
function bgPlace(bg, bgSize) {
  const w = (bgSize.w * bg.scale) / 100;
  const h = (bgSize.h * bg.scale) / 100;
  const rot = bg.rotation || 0;
  const turned = rot === 90 || rot === 270;
  const box = { x: bg.x, y: bg.y, w: turned ? h : w, h: turned ? w : h };
  const shift = { 0: [0, 0], 90: [h, 0], 180: [w, h], 270: [0, w] }[rot] || [0, 0];
  return { w, h, box, transform: `translate(${bg.x + shift[0]} ${bg.y + shift[1]}) rotate(${rot})` };
}

function extentOf(floor, bgSize) {
  let w = 0;
  let h = 0;
  for (const [x, y] of floor.outline) {
    w = Math.max(w, x);
    h = Math.max(h, y);
  }
  for (const { r } of rectsOf(floor)) {
    w = Math.max(w, r.x + r.w);
    h = Math.max(h, r.y + r.h);
  }
  const bg = floor.background;
  if (bg && bg.url && bgSize) {
    const { box } = bgPlace(bg, bgSize);
    w = Math.max(w, box.x + box.w);
    h = Math.max(h, box.y + box.h);
  }
  return { w, h };
}

/** Outline of a room made of several rectangles: the parts of their edges with no other rectangle outside them. */
function unionEdges(rects) {
  const eps = 1e-6;
  const segs = [];
  rects.forEach((a, i) => {
    const sides = [
      ["h", a.y, a.x, a.x + a.w, -1],
      ["h", a.y + a.h, a.x, a.x + a.w, 1],
      ["v", a.x, a.y, a.y + a.h, -1],
      ["v", a.x + a.w, a.y, a.y + a.h, 1],
    ];
    for (const [dir, c, s0, s1, sign] of sides) {
      const out = c + sign * eps;
      let parts = [[s0, s1]];
      rects.forEach((b, j) => {
        if (j === i) return;
        const [b0, b1, c0, c1] = dir === "h" ? [b.x, b.x + b.w, b.y, b.y + b.h] : [b.y, b.y + b.h, b.x, b.x + b.w];
        if (!(out > c0 && out < c1)) return;
        parts = parts.flatMap(([p0, p1]) => {
          if (b1 <= p0 || b0 >= p1) return [[p0, p1]];
          const keep = [];
          if (b0 > p0) keep.push([p0, b0]);
          if (b1 < p1) keep.push([b1, p1]);
          return keep;
        });
      });
      for (const [p0, p1] of parts) if (p1 - p0 > eps) segs.push(dir === "h" ? [p0, c, p1, c] : [c, p0, c, p1]);
    }
  });
  return segs.map(([x1, y1, x2, y2]) => `M ${x1} ${y1} L ${x2} ${y2}`).join(" ");
}

const inside = (a, b) => a.x >= b.x && a.y >= b.y && a.x + a.w <= b.x + b.w && a.y + a.h <= b.y + b.h;

/** Drop rectangles that lie completely in another of the same room; wall pins follow the new indexes. */
function pruneRects(floor) {
  floor.areas.forEach((a) => {
    const keep = a.rects.map((r, i) => !a.rects.some((o, j) => j !== i && inside(r, o) && (!inside(o, r) || j < i)));
    const index = [];
    let n = 0;
    keep.forEach((k, i) => (index[i] = k ? n++ : -1));
    for (const pin of Object.values(floor.pins)) {
      const m = pin.wall && pin.wall.match(/^area:(.+):(\d+):([nesw])$/);
      if (!m || m[1] !== a.area_id) continue;
      const ni = index[Number(m[2])];
      if (ni === undefined || ni < 0) {
        delete pin.wall; // its rectangle is gone: keep the last position
        delete pin.offset;
      } else pin.wall = `area:${m[1]}:${ni}:${m[3]}`;
    }
    a.rects = a.rects.filter((_r, i) => keep[i]);
  });
  floor.virtual_zones.forEach((z) => {
    z.rects = z.rects.filter((r, i) => !z.rects.some((o, j) => j !== i && inside(r, o) && (!inside(o, r) || j < i)));
  });
  return floor;
}

/** The whole plan resized around its origin (a line of known length was measured). */
function scaleFloor(floor, f) {
  const sr = (r) => ({ x: r2(r.x * f), y: r2(r.y * f), w: r2(r.w * f), h: r2(r.h * f) });
  floor.outline = floor.outline.map(([x, y]) => [r2(x * f), r2(y * f)]);
  floor.areas.forEach((a) => (a.rects = a.rects.map(sr)));
  floor.virtual_zones.forEach((z) => (z.rects = z.rects.map(sr)));
  for (const pin of Object.values(floor.pins)) {
    pin.x = r2(pin.x * f);
    pin.y = r2(pin.y * f);
    if (pin.offset !== undefined) pin.offset = r2(pin.offset * f);
  }
  const bg = floor.background;
  bg.x = r2(bg.x * f);
  bg.y = r2(bg.y * f);
  bg.scale = Math.round(bg.scale * f * 10000) / 10000;
  return floor;
}

// ------------------------------------------------------------------------------------------------ SVG import
// Format (see the example SVG): data-hp="outline" polygon, data-hp="room" rect / polygon / group of rects with
// data-hp-name, data-hp-outdoor="true", data-hp="away" rect, data-hp="scale" line with data-hp-length (metres),
// root data-hp-unit="cm" | "mm" | "m" (default cm).
const SVG_NS = "http://www.w3.org/2000/svg";
const SVG_KEEP = new Set(["svg", "g", "rect", "polygon", "polyline", "line", "title"]);
const UNITS = { m: 1, cm: 0.01, mm: 0.001 };

/** Only shapes, their geometry and data-hp attributes – no scripts, styles, links or event handlers. */
function cleanSvg(el) {
  const tag = el.localName;
  if (!SVG_KEEP.has(tag)) return null;
  const out = document.createElementNS(SVG_NS, tag);
  for (const a of el.attributes) {
    if (/^(x|y|width|height|x1|y1|x2|y2|points|transform|viewBox|id)$/.test(a.name) || a.name.startsWith("data-hp"))
      out.setAttribute(a.name, a.value);
  }
  if (tag === "title") out.textContent = el.textContent;
  else for (const c of el.children) {
    const k = cleanSvg(c);
    if (k) out.appendChild(k);
  }
  return out;
}

const norm = (t) =>
  String(t || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");

function inPolygon(pts, x, y) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, yi] = pts[i];
    const [xj, yj] = pts[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

/** A polygon with only horizontal and vertical edges → rectangles (cells merged per row, rows merged). */
function polygonRects(pts) {
  const xs = [...new Set(pts.map((p) => p[0]))].sort((a, b) => a - b);
  const ys = [...new Set(pts.map((p) => p[1]))].sort((a, b) => a - b);
  const rows = [];
  for (let j = 0; j < ys.length - 1; j++) {
    const row = [];
    for (let i = 0; i < xs.length - 1; i++) {
      if (!inPolygon(pts, (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)) continue;
      const last = row[row.length - 1];
      if (last && last.x + last.w === xs[i]) last.w = xs[i + 1] - last.x;
      else row.push({ x: xs[i], y: ys[j], w: xs[i + 1] - xs[i], h: ys[j + 1] - ys[j] });
    }
    rows.push(row);
  }
  const out = [];
  for (const row of rows)
    for (const r of row) {
      const above = out.find((o) => o.x === r.x && o.w === r.w && o.y + o.h === r.y);
      if (above) above.h += r.h;
      else out.push({ ...r });
    }
  return out;
}

const rectilinear = (pts) =>
  pts.every((p, i) => {
    const q = pts[(i + 1) % pts.length];
    return Math.abs(p[0] - q[0]) < 1e-6 || Math.abs(p[1] - q[1]) < 1e-6;
  });

/** Reads an SVG in the HomePresence format. Returns rooms etc. in metres (plan origin = top left of the content). */
function parsePlanSvg(text) {
  const doc = new DOMParser().parseFromString(text, "image/svg+xml");
  const src = doc.documentElement;
  if (!src || src.localName !== "svg" || doc.querySelector("parsererror")) return null;
  const root = cleanSvg(src);
  const vb = (root.getAttribute("viewBox") || "").split(/[\s,]+/).map(Number);
  const box =
    vb.length === 4 && vb.every(Number.isFinite)
      ? { x: vb[0], y: vb[1], w: vb[2], h: vb[3] }
      : { x: 0, y: 0, w: parseFloat(root.getAttribute("width")) || 1000, h: parseFloat(root.getAttribute("height")) || 1000 };
  root.setAttribute("viewBox", `${box.x} ${box.y} ${box.w} ${box.h}`);
  root.setAttribute("width", box.w);
  root.setAttribute("height", box.h);
  // measured in the page (hidden), so transforms and nested groups are taken into account
  const host = document.createElement("div");
  host.style.cssText = "position:fixed;left:-100000px;top:0;visibility:hidden;pointer-events:none";
  host.appendChild(root);
  document.body.appendChild(host);
  try {
    const inv = root.getScreenCTM().inverse();
    const map = (el) => {
      const m = inv.multiply(el.getScreenCTM());
      return { f: (x, y) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f], straight: Math.abs(m.b) < 1e-9 && Math.abs(m.c) < 1e-9 };
    };
    const warnings = [];
    const shapeRects = (el, name) => {
      const t = map(el);
      let pts;
      if (el.localName === "rect") {
        const [x, y, w, h] = ["x", "y", "width", "height"].map((k) => parseFloat(el.getAttribute(k)) || 0);
        pts = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]].map(([a, b]) => t.f(a, b));
      } else if (el.localName === "polygon" || el.localName === "polyline") {
        const n = (el.getAttribute("points") || "").trim().split(/[\s,]+/).map(Number);
        pts = [];
        for (let i = 0; i + 1 < n.length; i += 2) pts.push(t.f(n[i], n[i + 1]));
      } else return [];
      if (pts.length < 3) return [];
      if (rectilinear(pts)) return polygonRects(pts);
      warnings.push(`${name}: ${"approx"}`);
      const xs = pts.map((p) => p[0]);
      const ys = pts.map((p) => p[1]);
      const x = Math.min(...xs);
      const y = Math.min(...ys);
      return [{ x, y, w: Math.max(...xs) - x, h: Math.max(...ys) - y }];
    };
    const nameOf = (el) =>
      el.getAttribute("data-hp-name") || (el.querySelector(":scope > title") || {}).textContent || el.getAttribute("id") || "";
    let outline = [];
    const ol = root.querySelector('[data-hp="outline"]');
    if (ol && ol.getAttribute("points")) {
      const t = map(ol);
      const n = ol.getAttribute("points").trim().split(/[\s,]+/).map(Number);
      for (let i = 0; i + 1 < n.length; i += 2) outline.push(t.f(n[i], n[i + 1]));
    } else if (ol && ol.localName === "rect") outline = shapeRects(ol, "outline").flatMap((r) => [[r.x, r.y], [r.x + r.w, r.y], [r.x + r.w, r.y + r.h], [r.x, r.y + r.h]]);
    const rooms = [];
    for (const el of root.querySelectorAll('[data-hp="room"]')) {
      if (el.parentElement && el.parentElement.closest('[data-hp="room"]')) continue; // part of a room group
      const name = nameOf(el).trim();
      const parts = el.localName === "g" ? [...el.querySelectorAll("rect, polygon, polyline")] : [el];
      const rects = parts.flatMap((p) => shapeRects(p, name));
      if (rects.length) rooms.push({ name, outdoor: el.getAttribute("data-hp-outdoor") === "true", rects });
    }
    const away = [...root.querySelectorAll('[data-hp="away"]')].flatMap((el) => shapeRects(el, "away"));
    // scale: a line of known length wins over the unit
    let f = UNITS[(src.getAttribute("data-hp-unit") || "cm").toLowerCase()] || 0.01;
    let scaleFrom = src.getAttribute("data-hp-unit") || "cm";
    const line = root.querySelector('[data-hp="scale"]');
    if (line && Number(line.getAttribute("data-hp-length")) > 0) {
      const t = map(line);
      const [a, b] = [
        t.f(+line.getAttribute("x1") || 0, +line.getAttribute("y1") || 0),
        t.f(+line.getAttribute("x2") || 0, +line.getAttribute("y2") || 0),
      ];
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (len > 0) {
        f = Number(line.getAttribute("data-hp-length")) / len;
        scaleFrom = `${line.getAttribute("data-hp-length")} m line`;
      }
    }
    const all = [...outline, ...rooms.flatMap((r) => r.rects.flatMap((q) => [[q.x, q.y]])), ...away.map((q) => [q.x, q.y])];
    if (!all.length) return { empty: true };
    const min = { x: Math.min(...all.map((p) => p[0])), y: Math.min(...all.map((p) => p[1])) };
    const mp = ([x, y]) => [r2((x - min.x) * f), r2((y - min.y) * f)];
    const mr = (q) => ({ x: r2((q.x - min.x) * f), y: r2((q.y - min.y) * f), w: r2(q.w * f), h: r2(q.h * f) });
    return {
      outline: outline.map(mp),
      rooms: rooms.map((r) => ({ ...r, rects: r.rects.map(mr).filter((q) => q.w >= 0.05 && q.h >= 0.05) })),
      away: away.map(mr),
      warnings,
      scaleFrom,
      // where the SVG itself lies on the plan when used as background (1 px of the image = 1 SVG unit)
      background: { x: r2((box.x - min.x) * f), y: r2((box.y - min.y) * f), scale: Math.round(f * 100 * 10000) / 10000, w: box.w, h: box.h },
    };
  } finally {
    host.remove();
  }
}

/** The original SVG with a pixel size (1 px = 1 unit), so it can be placed exactly as background. */
function sizedSvg(text, w, h) {
  const doc = new DOMParser().parseFromString(text, "image/svg+xml");
  doc.documentElement.setAttribute("width", w);
  doc.documentElement.setAttribute("height", h);
  return new XMLSerializer().serializeToString(doc);
}

// ------------------------------------------------------------------------------------------------ walls
const WALL_SNAP_M = 0.5; // windows and doors snap to a wall this close
const OPENING_BAR_M = 0.8; // drawn length of a window or door on its wall

/** Every wall: the edges of the outer wall and of all area rectangles, each with a stable reference. */
function walls(floor) {
  const out = [];
  const o = floor.outline;
  const n = o.length;
  for (let i = 0; n >= 2 && i < (n === 2 ? 1 : n); i++) out.push({ ref: `outline:${i}`, a: o[i], b: o[(i + 1) % n] });
  floor.areas.forEach((area) =>
    area.rects.forEach((r, ri) => {
      const id = `area:${area.area_id}:${ri}`;
      out.push({ ref: `${id}:n`, a: [r.x, r.y], b: [r.x + r.w, r.y] });
      out.push({ ref: `${id}:e`, a: [r.x + r.w, r.y], b: [r.x + r.w, r.y + r.h] });
      out.push({ ref: `${id}:s`, a: [r.x, r.y + r.h], b: [r.x + r.w, r.y + r.h] });
      out.push({ ref: `${id}:w`, a: [r.x, r.y], b: [r.x, r.y + r.h] });
    }),
  );
  return out;
}

const wallAngle = (e) => {
  const deg = (Math.atan2(e.b[1] - e.a[1], e.b[0] - e.a[0]) * 180) / Math.PI;
  return Math.round(((deg % 180) + 180) % 180);
};

/** Point on a wall at `offset` metres from its start (clamped to the wall). */
function onWall(e, offset) {
  const len = Math.hypot(e.b[0] - e.a[0], e.b[1] - e.a[1]) || 1;
  const t = Math.min(Math.max(offset, 0), len) / len;
  return { x: r2(e.a[0] + t * (e.b[0] - e.a[0])), y: r2(e.a[1] + t * (e.b[1] - e.a[1])), angle: wallAngle(e) };
}

/** The nearest wall within WALL_SNAP_M: reference, offset along it and the snapped point. */
function snapToWall(floor, p) {
  let best = null;
  for (const e of walls(floor)) {
    const dx = e.b[0] - e.a[0];
    const dy = e.b[1] - e.a[1];
    const len2 = dx * dx + dy * dy;
    if (!len2) continue;
    const t = Math.min(1, Math.max(0, ((p.x - e.a[0]) * dx + (p.y - e.a[1]) * dy) / len2));
    const qx = e.a[0] + t * dx;
    const qy = e.a[1] + t * dy;
    const d = Math.hypot(p.x - qx, p.y - qy);
    if (d <= WALL_SNAP_M && (!best || d < best.d)) best = { d, e, offset: r2(t * Math.sqrt(len2)) };
  }
  if (!best) return null;
  return { wall: best.e.ref, offset: best.offset, ...onWall(best.e, best.offset) };
}

/** Where a pin is now: on its wall if the wall still exists, else at its stored position. */
function pinPos(floor, pin) {
  if (pin.wall) {
    const e = walls(floor).find((w) => w.ref === pin.wall);
    if (e) return onWall(e, pin.offset || 0);
  }
  return { x: pin.x, y: pin.y, angle: pin.angle || 0 };
}

// ------------------------------------------------------------------------------------------------ entities
const OPENING_CLASSES = {
  binary_sensor: ["door", "window", "garage_door", "opening"],
  cover: ["window", "door", "garage"],
};

function isOpening(hass, eid) {
  const domain = eid.split(".")[0];
  if (domain === "lock") return true;
  const dc = hass.states[eid] && hass.states[eid].attributes.device_class;
  return !!(OPENING_CLASSES[domain] && OPENING_CLASSES[domain].includes(dc));
}

function entityType(hass, eid) {
  const domain = eid.split(".")[0];
  const dc = hass.states[eid] && hass.states[eid].attributes.device_class;
  if (domain === "light" || domain === "switch") return "light";
  if (isOpening(hass, eid)) return "opening";
  if (domain === "climate" || domain === "fan" || domain === "humidifier" || domain === "water_heater") return "climate";
  if (domain === "sensor" && ["temperature", "humidity"].includes(dc)) return "climate";
  if (domain === "media_player") return "media";
  if (domain === "sensor" || domain === "binary_sensor") return "sensor";
  return "other";
}

/** Area of an entity: its own, else its device's (as Home Assistant does it). */
function entityArea(hass, eid) {
  const e = hass.entities && hass.entities[eid];
  if (!e) return null;
  if (e.area_id) return e.area_id;
  const dev = e.device_id && hass.devices && hass.devices[e.device_id];
  return (dev && dev.area_id) || null;
}

/** Entities worth placing: visible, not configuration or diagnostics, with a state. */
function placeable(hass) {
  return Object.values(hass.entities || {})
    .filter((e) => !e.hidden && !e.entity_category && hass.states[e.entity_id])
    .map((e) => e.entity_id);
}

const entityName = (hass, eid) => (hass.states[eid] && hass.states[eid].attributes.friendly_name) || eid;

/** Largest rect of a list – where the label goes. */
const largest = (rects) => rects.reduce((a, b) => (b.w * b.h > a.w * a.h ? b : a), rects[0]);

// ------------------------------------------------------------------------------------------------ live view
const FILTERS = ["light", "opening", "climate", "media", "persons", "devices", "alarm", "scanners", "sensor"];
const DEFAULT_FILTERS = ["light", "opening", "climate", "media", "persons", "devices", "alarm"];
const TOGGLE_DOMAINS = ["light", "switch", "fan", "input_boolean"]; // a tap toggles only these – never a lock or cover
const SKIP_DOMAINS = new Set([
  "automation", "button", "calendar", "camera", "conversation", "device_tracker", "event", "image", "input_button",
  "input_datetime", "input_number", "input_select", "input_text", "notify", "number", "person", "scene", "script",
  "select", "stt", "sun", "text", "todo", "tts", "update", "wake_word", "weather", "zone", "alarm_control_panel",
]);
const ALARM_COLORS = {
  away: "#2196f3",
  home: "#ff9800",
  night: "#9c27b0",
  vacation: "#00bcd4",
  custom_bypass: "#795548",
  always_on: "#4caf50",
};
const LONG_PRESS_MS = 500;
const PENDING_MS = 4000; // a toggled device shows "busy" until its state changes, at most this long
const FILTER_ICONS = {
  light: "mdi:lightbulb-outline",
  opening: "mdi:window-open-variant",
  climate: "mdi:thermostat",
  media: "mdi:speaker",
  persons: "mdi:account-multiple-outline",
  devices: "mdi:cellphone",
  alarm: "mdi:shield-home-outline",
  scanners: "mdi:bluetooth",
  sensor: "mdi:eye-outline",
};
const ICON_PX = 30;
const AVATAR_PX = 38;
const DEVICE_PX = 22;
const ON_STATES = ["on", "open", "opening", "unlocked", "playing", "heat", "cool", "heat_cool", "auto", "dry", "fan_only"];
const DEVICE_ICONS = { phone: "mdi:cellphone", watch: "mdi:watch", tablet: "mdi:tablet", laptop: "mdi:laptop" };

/** Filter group of an entity in the view ("sensor" holds everything else). */
function viewGroup(hass, eid) {
  const t = entityType(hass, eid);
  return t === "other" ? "sensor" : t;
}

/** Entities the view shows on its own (with an area, not ours, not config/diagnostic, not a helper). */
function viewEntities(hass, exclude) {
  const ex = new Set(exclude.entities);
  return Object.values(hass.entities || {})
    .filter(
      (e) =>
        !e.hidden &&
        !e.entity_category &&
        e.platform !== "homepresence" &&
        hass.states[e.entity_id] &&
        !SKIP_DOMAINS.has(e.entity_id.split(".")[0]) &&
        !ex.has(e.entity_id) &&
        !(e.labels || []).some((l) => exclude.labels.includes(l)),
    )
    .map((e) => e.entity_id);
}

/** `exclude` of the card config: a list (ids with a dot are entities, else labels) or {entities, labels}. */
function parseExclude(value) {
  if (!value) return { entities: [], labels: [] };
  if (Array.isArray(value)) {
    return { entities: value.filter((v) => v.includes(".")), labels: value.filter((v) => !v.includes(".")) };
  }
  return { entities: value.entities || [], labels: value.labels || [] };
}

/** Even, collision-free grid of n cells in rect r: centres and the cell size. */
function gridLayout(n, r) {
  if (!n || r.w <= 0 || r.h <= 0) return { cell: 0, points: [] };
  let best = null;
  for (let cols = 1; cols <= n; cols++) {
    const rows = Math.ceil(n / cols);
    const cell = Math.min(r.w / cols, r.h / rows);
    if (!best || cell > best.cell) best = { cols, rows, cell };
  }
  const { cols, rows, cell } = best;
  const x0 = r.x + (r.w - cols * cell) / 2 + cell / 2;
  const y0 = r.y + (r.h - rows * cell) / 2 + cell / 2;
  const points = [];
  for (let i = 0; i < n; i++) points.push({ x: x0 + (i % cols) * cell, y: y0 + Math.floor(i / cols) * cell });
  return { cell, points };
}

/** k points fanned out around a centre (one at the centre itself). */
function fan(c, k, step) {
  if (k <= 0) return [];
  if (k === 1) return [{ x: c.x, y: c.y }];
  const rad = step / (2 * Math.sin(Math.PI / k));
  return Array.from({ length: k }, (_, i) => {
    const a = -Math.PI / 2 + (2 * Math.PI * i) / k;
    return { x: c.x + rad * Math.cos(a), y: c.y + rad * Math.sin(a) };
  });
}

/** Point on the border of rect r nearest to p (p outside), or the nearest border point (p inside). */
function edgeToward(r, p) {
  const x = Math.min(Math.max(p.x, r.x), r.x + r.w);
  const y = Math.min(Math.max(p.y, r.y), r.y + r.h);
  if (x !== p.x || y !== p.y) return { x, y };
  const d = [p.x - r.x, r.x + r.w - p.x, p.y - r.y, r.y + r.h - p.y];
  const i = d.indexOf(Math.min(...d));
  return [{ x: r.x, y: p.y }, { x: r.x + r.w, y: p.y }, { x: p.x, y: r.y }, { x: p.x, y: r.y + r.h }][i];
}

function bbox(points) {
  if (!points.length) return null;
  const xs = points.map((p) => p[0]);
  const ys = points.map((p) => p[1]);
  const x = Math.min(...xs);
  const y = Math.min(...ys);
  return { x, y, w: Math.max(...xs) - x, h: Math.max(...ys) - y };
}

const initials = (name) =>
  String(name || "?")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0].toUpperCase())
    .join("");

/** Colour of an entity icon by its state (light: its own colour). */
function stateColor(st) {
  if (!st) return null;
  const domain = st.entity_id.split(".")[0];
  if (st.state === "unavailable") return "var(--disabled-text-color, #bbb)";
  if ((domain === "light" || domain === "switch") && st.state === "on") {
    const rgb = st.attributes.rgb_color;
    return rgb ? `rgb(${rgb.join(",")})` : "var(--state-light-active-color, #ffc107)";
  }
  if (ON_STATES.includes(st.state)) return "var(--state-active-color, #ff9800)";
  return null;
}

/** Alarmo: which modes watch a sensor, and how it stands now. */
function alarmStatus(cfg, panel, st) {
  if (!cfg || cfg.enabled === false) return null;
  const modes = (cfg.modes || []).map((m) => m.replace(/^armed_/, ""));
  if (cfg.always_on) modes.push("always_on");
  if (!modes.length) return null;
  const pst = panel ? panel.state : "disarmed";
  const armed = pst.startsWith("armed_") ? pst.slice(6) : (panel && panel.attributes.arm_mode || "").replace(/^armed_/, "");
  const active = pst.startsWith("armed_") || pst === "triggered" || pst === "pending";
  const monitored = !!cfg.always_on || (active && modes.includes(armed));
  const bypassed = !!(panel && (panel.attributes.bypassed_sensors || []).includes(cfg.entity_id));
  const open = !!st && ["on", "open", "unlocked"].includes(st.state);
  return { modes, monitored, bypassed, alert: monitored && open && !bypassed };
}

function ringGradient(modes, colors) {
  const n = modes.length;
  return `conic-gradient(${modes
    .map((m, i) => `${colors[m] || "#888"} ${(i * 100) / n}% ${((i + 1) * 100) / n}%`)
    .join(", ")})`;
}

// ------------------------------------------------------------------------------------------------ card
class HomePresenceFloorCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
    _map: { state: true },
    _meta: { state: true },
    _floorId: { state: true },
    _edit: { state: true },
    _draft: { state: true },
    _tool: { state: true },
    _grid: { state: true },
    _areaId: { state: true },
    _sel: { state: true },
    _preview: { state: true },
    _msg: { state: true },
    _history: { state: true },
    _measure: { state: true },
    _import: { state: true },
    _busy: { state: true },
    _bgHref: { state: true },
    _realLength: { state: true },
    _error: { state: true },
    _bgSize: { state: true },
    _dirty: { state: true },
    _pinSel: { state: true },
    _armed: { state: true },
    _ghost: { state: true },
    _listArea: { state: true },
    _allAreas: { state: true },
    _type: { state: true },
    _search: { state: true },
    _live: { state: true },
    _alarmo: { state: true },
    _filters: { state: true },
    _personSel: { state: true },
    _lightsOff: { state: true },
    _wrapW: { state: true },
    _calib: { state: true },
    _layersOpen: { state: true },
    _pending: { state: true },
  };

  constructor() {
    super();
    // initialised here, not as class fields: class fields would shadow Lit's reactive properties
    this._map = null;
    this._edit = false;
    this._tool = "select";
    this._grid = 0.5;
    this._sel = null;
    this._preview = null;
    this._drag = null;
    this._dirty = false;
    this._loading = false;
    this._pinSel = null;
    this._armed = null;
    this._ghost = null;
    this._listArea = null;
    this._allAreas = false;
    this._type = "all";
    this._search = "";
    this._listDrag = null;
    this._revs = {};
    this._history = null;
    this._measure = null;
    this._realLength = "";
    this._import = null;
    this._busy = false;
    this._bgHref = null;
    this._bgUrl = undefined;
    this._live = null;
    this._alarmo = null;
    this._filters = null;
    this._personSel = null;
    this._lightsOff = null;
    this._wrapW = 0;
    this._liveSub = null;
    this._press = null;
    this._calib = null;
    this._layersOpen = null;
    this._pending = {};
    this._sheetOpen = false;
  }

  static getStubConfig(hass) {
    const floors = Object.keys((hass && hass.floors) || {});
    return { floor: floors[0] || NO_FLOOR };
  }

  setConfig(config) {
    this._config = { ...config };
    this._filters = null; // re-read: stored choice of this user, else the card's defaults
    if (this._map) this._floorId = this._config.floor || this._floorId;
  }

  getCardSize() {
    return 6;
  }

  _t(key, params) {
    const lang = ((this.hass && (this.hass.locale?.language || this.hass.language)) || "en").slice(0, 2);
    const texts = LANGUAGES.includes(lang) ? TEXT[lang] : TEXT.en;
    const text = texts[key] || TEXT.en[key] || key;
    return params ? text.replace(/\{(\w+)\}/g, (_, k) => String(params[k])) : text;
  }

  updated(changed) {
    if (changed.has("hass") && this.hass && !this._map && !this._loading && !this._error) this._load();
    // a sheet that just opened gets the focus (keyboard and screen readers land in it) and is scrolled into view
    const sheet = this.renderRoot && this.renderRoot.querySelector(".sheet");
    if (sheet && !this._sheetOpen) {
      this._sheetOpen = true;
      sheet.focus({ preventScroll: true });
      if (sheet.scrollIntoView) sheet.scrollIntoView({ block: "nearest" });
    } else if (!sheet) this._sheetOpen = false;
    if (this.hass && this.isConnected) this._subscribe();
    if (!this._edit) this._watchSize();
    if (this._map && !this._edit) {
      // the view shows the background of the floor it shows
      const floor = this._map.floors[this._floorId];
      const url = (floor && floor.background && floor.background.url) || null;
      if (url !== this._bgUrl) this._loadBg(url);
    }
  }

  async _load() {
    this._loading = true;
    try {
      const res = await this.hass.callWS({ type: `${WS}/get` });
      this._map = res.map;
      this._meta = { floors: res.floors, areas: res.areas };
      this._revs = res.revs || {};
      this._floorId = (this._config && this._config.floor) || (res.floors[0] && res.floors[0].floor_id) || NO_FLOOR;
    } catch (err) {
      this._error = (err && err.message) || String(err);
    } finally {
      this._loading = false;
    }
  }

  _retry() {
    this._error = null;
    this._load();
  }

  get _isAdmin() {
    return !!(this.hass && this.hass.user && this.hass.user.is_admin);
  }

  _areaName(id) {
    const a = this._meta && this._meta.areas.find((x) => x.area_id === id);
    return a ? a.name : id;
  }

  _floorName(id) {
    if (id === NO_FLOOR) return this._t("no_floor");
    const f = this._meta && this._meta.floors.find((x) => x.floor_id === id);
    return f ? f.name : id;
  }

  // -------------------------------------------------------------------------------------------- render
  render() {
    if (this._error) {
      return html`<ha-card><div class="state-msg" role="alert">
        <ha-icon icon="mdi:alert-circle-outline"></ha-icon>
        <div class="error">${this._error}</div>
        <button class="small retry" @click=${this._retry}>${this._t("retry")}</button>
      </div></ha-card>`;
    }
    if (!this._map) {
      return html`<ha-card><div class="state-msg" aria-busy="true">
        <span class="spinner" aria-hidden="true"></span><div>${this._t("loading")}</div>
      </div></ha-card>`;
    }
    return html`<ha-card>${this._edit ? this._renderEditor() : this._renderView()}</ha-card>`;
  }

  // -------------------------------------------------------------------------------------------- live view
  connectedCallback() {
    super.connectedCallback();
    if (this.hass) this._subscribe();
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    this._unsubscribe();
    if (this._resize) this._resize.disconnect();
    this._resize = null;
  }

  _subscribe() {
    if (this._liveSub || !this.hass || !this.hass.connection) return;
    this._liveSub = this.hass.connection
      .subscribeMessage((msg) => (this._live = msg), { type: `${WS}/subscribe_live` })
      .catch(() => {
        this._liveSub = null;
        return null;
      });
    this._loadAlarmo();
  }

  _unsubscribe() {
    const sub = this._liveSub;
    this._liveSub = null;
    if (sub) sub.then((unsub) => unsub && unsub()).catch(() => {});
  }

  /** Alarmo's sensor set-up – read through its own WebSocket command, never from its storage file. */
  async _loadAlarmo() {
    const hasAlarmo = Object.values(this.hass.entities || {}).some((e) => e.platform === "alarmo");
    if (!hasAlarmo) return;
    try {
      this._alarmo = await this.hass.callWS({ type: "alarmo/sensors" });
    } catch (err) {
      this._alarmo = null;
    }
  }

  get _alarmPanel() {
    const id =
      (this._config && this._config.alarm_panel) ||
      Object.values(this.hass.entities || {}).find(
        (e) => e.platform === "alarmo" && e.entity_id.startsWith("alarm_control_panel."),
      )?.entity_id;
    return id ? this.hass.states[id] : null;
  }

  get _alarmColors() {
    return { ...ALARM_COLORS, ...((this._config && this._config.alarm_colors) || {}) };
  }

  _filterKey() {
    const user = (this.hass && this.hass.user && this.hass.user.id) || "user";
    return `homepresence-floor-card:${user}:${(this._config && this._config.floor) || "any"}:filters`;
  }

  get _activeFilters() {
    if (this._filters) return this._filters;
    let stored = null;
    try {
      stored = JSON.parse(window.localStorage.getItem(this._filterKey()) || "null");
    } catch (err) {
      stored = null;
    }
    const base = (this._config && this._config.filters) || DEFAULT_FILTERS;
    this._filters = Array.isArray(stored) ? stored.filter((f) => FILTERS.includes(f)) : [...base];
    return this._filters;
  }

  get _layersShown() {
    if (this._layersOpen !== null) return this._layersOpen;
    try {
      this._layersOpen = window.localStorage.getItem(`${this._filterKey()}:open`) === "1";
    } catch (err) {
      this._layersOpen = false;
    }
    return this._layersOpen;
  }

  _toggleLayers() {
    this._layersOpen = !this._layersShown;
    try {
      window.localStorage.setItem(`${this._filterKey()}:open`, this._layersOpen ? "1" : "0");
    } catch (err) {
      // the choice lasts until reload
    }
  }

  _haptic(type) {
    this.dispatchEvent(new CustomEvent("haptic", { detail: type, bubbles: true, composed: true }));
  }

  _closeSheets() {
    this._personSel = null;
    if (this._lightsOff && !this._lightsOff.busy) this._lightsOff = null;
  }

  _sheetKey(ev) {
    if (ev.key === "Escape") {
      ev.stopPropagation();
      this._closeSheets();
    }
  }

  _renderSheet(content, label) {
    return html`<div class="overlay" @click=${(e) => e.target === e.currentTarget && this._closeSheets()}
      @keydown=${this._sheetKey}>
      <div class="sheet" role="dialog" aria-modal="true" aria-label=${label} tabindex="-1">${content}</div>
    </div>`;
  }

  _toggleFilter(f) {
    const cur = this._activeFilters;
    this._filters = cur.includes(f) ? cur.filter((x) => x !== f) : [...cur, f];
    try {
      window.localStorage.setItem(this._filterKey(), JSON.stringify(this._filters));
    } catch (err) {
      // private mode or full storage: the choice lasts until reload
    }
  }

  _watchSize() {
    const wrap = this.renderRoot && this.renderRoot.querySelector(".plan-wrap.view");
    if (!wrap || wrap === this._watched) return;
    if (this._resize) this._resize.disconnect();
    this._watched = wrap;
    if (typeof ResizeObserver === "undefined") {
      this._wrapW = wrap.clientWidth;
      return;
    }
    this._resize = new ResizeObserver((entries) => {
      const w = Math.round(entries[0].contentRect.width);
      if (w && w !== this._wrapW) this._wrapW = w;
    });
    this._resize.observe(wrap);
  }

  _renderView() {
    const floor = this._map.floors[this._floorId];
    // without a fixed floor (sidebar page, or a card set up so) the floor can be picked here
    const floors = this._meta.floors.map((f) => f.floor_id);
    if (this._meta.areas.some((a) => a.floor_id === NO_FLOOR) || this._map.floors[NO_FLOOR]) floors.push(NO_FLOOR);
    const filters = this._activeFilters;
    const showOff = this._config.lights_off !== false && this.hass && this.hass.services?.homepresence?.lights_off_unoccupied;
    return html`
      <div class="head">
        ${this._config.floor || floors.length < 2
          ? html`<span class="title">${this._config.title || this._floorName(this._floorId)}</span>`
          : html`<select class="title" aria-label=${this._t("floor")} @change=${(e) => (this._floorId = e.target.value)}>
              ${floors.map((f) => html`<option value=${f} ?selected=${f === this._floorId}>${this._floorName(f)}</option>`)}
            </select>`}
        <span class="spacer"></span>
        ${showOff && floor
          ? html`<button class="icon-btn lights-off" @click=${this._lightsOffPreview} ?disabled=${this._lightsOff?.busy}
              title=${this._t("lights_off")} aria-label=${this._t("lights_off")}>
              <ha-icon icon="mdi:lightbulb-group-off-outline"></ha-icon><span class="label">${this._t("lights_off")}</span>
            </button>`
          : nothing}
        ${floor && !this._calib
          ? html`<button class="icon-btn layers-btn ${this._layersShown ? "on" : ""}" @click=${this._toggleLayers}
              aria-expanded=${this._layersShown} aria-controls="layers" title=${this._t("layers")} aria-label=${this._t("layers")}>
              <ha-icon icon="mdi:layers-outline"></ha-icon><span class="label">${this._t("layers")}</span>
            </button>`
          : nothing}
        ${this._isAdmin && floor && !this._calib
          ? html`<button class="icon-btn calib-btn" @click=${this._startCalib} title=${this._t("calibrate")} aria-label=${this._t("calibrate")}>
              <ha-icon icon="mdi:crosshairs-gps"></ha-icon><span class="label">${this._t("calibrate")}</span>
            </button>`
          : nothing}
        ${this._isAdmin && floor
          ? html`<button class="icon-btn edit-btn" @click=${this._startEdit} title=${this._t("edit")} aria-label=${this._t("edit")}>
              <ha-icon icon="mdi:pencil-outline"></ha-icon><span class="label">${this._t("edit")}</span>
            </button>`
          : nothing}
      </div>
      ${this._calib ? this._renderCalibBar(floor) : nothing}
      ${this._calib || !floor || !this._layersShown
        ? nothing
        : html`<div class="chips layers" id="layers" role="group" aria-label=${this._t("layers")}>
            ${FILTERS.map(
              (f) => html`<button class="chip ${filters.includes(f) ? "on" : ""}" aria-pressed=${filters.includes(f)}
                data-filter=${f} @click=${() => this._toggleFilter(f)}>
                <ha-icon icon=${FILTER_ICONS[f]}></ha-icon>${this._t(`v_${f === "light" ? "lights" : f}`)}</button>`,
            )}
          </div>`}
      ${this._live && this._live.loaded === false && (filters.includes("persons") || filters.includes("devices"))
        ? html`<div class="hint">${this._t("not_loaded")}</div>`
        : nothing}
      ${floor
        ? this._renderPlan(floor, false)
        : html`<div class="state-msg empty">
            <ha-icon icon="mdi:floor-plan"></ha-icon>
            <div>${this._t(this._isAdmin ? "no_plan" : "no_plan_user")}</div>
            ${this._isAdmin
              ? html`<button class="primary draw-plan" @click=${this._startEdit}>${this._t("draw_plan")}</button>`
              : nothing}
          </div>`}
      ${floor ? this._renderAwayList(floor) : nothing}
      ${filters.includes("alarm") && !this._calib ? this._renderLegend() : nothing}
      ${this._personSel ? this._renderPerson() : nothing}
      ${this._lightsOff && this._lightsOff.plan ? this._renderLightsOff() : nothing}
    `;
  }

  // -------------------------------------------------------------------------------------------- calibration
  async _startCalib() {
    this._personSel = null;
    this._lightsOff = null;
    const devices = (this._live && this._live.devices) || [];
    this._calib = { device: devices[0] ? devices[0].id : "", duration: 30, samples: [], coverage: {}, rec: null, sel: null };
    await this._loadSamples();
  }

  async _loadSamples() {
    try {
      const res = await this.hass.callWS({ type: `${WS}/list_samples`, floor_id: this._floorId });
      if (!this._calib) return; // Done was pressed meanwhile
      this._calib = { ...this._calib, samples: res.samples, coverage: res.coverage };
    } catch (err) {
      this._toast((err && err.message) || String(err));
    }
  }

  _stopCalib() {
    if (this._calib && this._calib.unsub) this._calib.unsub.then((u) => u && u()).catch(() => {});
    this._calib = null;
  }

  _calibTap(ev) {
    const c = this._calib;
    if (!c || c.rec || !c.device) return;
    if (ev.target.closest && ev.target.closest("[data-sample]")) return;
    const p = this._point(ev);
    const x = r2(p.x);
    const y = r2(p.y);
    const rec = { x, y, elapsed: 0, duration: c.duration };
    const unsub = this.hass.connection
      .subscribeMessage((e) => this._calibEvent(e), {
        type: `${WS}/record_sample`,
        device: c.device,
        floor_id: this._floorId,
        x,
        y,
        duration_s: c.duration,
      })
      .catch((err) => {
        this._calib = { ...this._calib, rec: null, unsub: null };
        this._toast((err && err.message) || String(err));
        return null;
      });
    this._calib = { ...c, rec, unsub, sel: null };
  }

  _calibEvent(e) {
    const c = this._calib;
    if (!c) return;
    if (e.type === "progress") {
      this._calib = { ...c, rec: { ...c.rec, elapsed: e.elapsed, scanners: e.scanners } };
      return;
    }
    if (c.unsub) c.unsub.then((u) => u && u()).catch(() => {});
    if (e.type === "done") {
      const coverage = { ...c.coverage, [e.sample.area_id]: (c.coverage[e.sample.area_id] || 0) + 1 };
      this._calib = { ...c, rec: null, unsub: null, samples: [...c.samples, e.sample], coverage };
      this._toast(this._t("sample_saved", { area: this._areaName(e.sample.area_id), n: Object.keys(e.sample.rssi).length }));
    } else {
      this._calib = { ...c, rec: null, unsub: null };
      this._toast(e.message || "error");
    }
  }

  async _deleteSample(id) {
    try {
      await this.hass.callWS({ type: `${WS}/delete_sample`, sample_id: id });
      this._calib = { ...this._calib, sel: null };
      await this._loadSamples();
    } catch (err) {
      this._toast((err && err.message) || String(err));
    }
  }

  _renderCalibBar(floor) {
    const c = this._calib;
    const devices = (this._live && this._live.devices) || [];
    const missing = floor ? floor.areas.filter((a) => !a.outdoor && !c.coverage[a.area_id]).map((a) => this._areaName(a.area_id)) : [];
    const sel = c.sel && c.samples.find((s) => s.id === c.sel);
    return html`<div class="calib">
      <div class="toolbar">
        <label>${this._t("device")}
          <select class="calib-device" @change=${(e) => (this._calib = { ...this._calib, device: e.target.value })} ?disabled=${!!c.rec}>
            ${devices.map((d) => html`<option value=${d.id} ?selected=${d.id === c.device}>${d.name}</option>`)}
          </select>
        </label>
        <label class="num">${this._t("seconds")}
          <input type="number" min="5" max="300" .value=${String(c.duration)} ?disabled=${!!c.rec}
            @change=${(e) => (this._calib = { ...this._calib, duration: Math.min(300, Math.max(5, Number(e.target.value) || 30)) })} />
        </label>
        <span class="spacer"></span>
        <button class="small" @click=${this._stopCalib}>${this._t("done")}</button>
      </div>
      ${!devices.length ? html`<div class="msg">${this._t("no_devices")}</div>` : nothing}
      ${c.rec
        ? html`<div class="msg ok rec">${this._t("recording", { left: Math.max(0, Math.round(c.rec.duration - c.rec.elapsed)), n: c.rec.scanners || 0 })}</div>`
        : html`<div class="hint">${this._t("hint_calib")}</div>`}
      <div class="hint">${this._t("samples_count", { n: c.samples.length })}${missing.length ? html` · ${this._t("no_samples")}: ${missing.join(", ")}` : nothing}</div>
      ${sel
        ? html`<div class="toolbar">
            <span>${this._areaName(sel.area_id)} · ${sel.ts.slice(0, 16).replace("T", " ")} · ${Object.keys(sel.rssi).length} ${this._t("scanners")}</span>
            <button class="small danger" @click=${() => this._deleteSample(sel.id)}>${this._t("delete_sample")}</button>
          </div>`
        : nothing}
    </div>`;
  }

  _renderSamples(label) {
    const c = this._calib;
    const r = Math.max(0.12, label * 0.35);
    const out = c.samples.map(
      (s) => svg`<circle class="sample ${s.device === c.device ? "mine" : ""} ${c.sel === s.id ? "sel" : ""}" cx=${s.x} cy=${s.y} r=${r}
        data-sample=${s.id} @click=${(e) => {
          e.stopPropagation();
          this._calib = { ...this._calib, sel: s.id };
        }} />`,
    );
    if (c.rec) {
      const frac = c.rec.duration ? Math.min(1, c.rec.elapsed / c.rec.duration) : 0;
      out.push(svg`<circle class="rec-spot" cx=${c.rec.x} cy=${c.rec.y} r=${r * 2.2} />
        <circle class="rec-ring" cx=${c.rec.x} cy=${c.rec.y} r=${r * 2.2} pathLength="100" stroke-dasharray="${frac * 100} 100" />`);
    }
    return out;
  }

  /** Everything the view puts on the plan, in plan metres: entity icons, persons, devices, lines. */
  _viewModel(floor, vb, label) {
    const hass = this.hass;
    const filters = this._activeFilters;
    const pxPerM = (this._wrapW || 600) / vb.w;
    const exclude = parseExclude(this._config.exclude);
    const planAreas = new Set(floor.areas.map((a) => a.area_id));
    const alarmCfg = filters.includes("alarm") && this._alarmo ? this._alarmo : null;
    const panel = alarmCfg ? this._alarmPanel : null;
    const shown = (eid) => filters.includes(viewGroup(hass, eid)) || !!(alarmCfg && alarmCfg[eid]);
    const live = this._live && this._live.loaded ? this._live : null;

    // entities: pinned ones at their pin, the others in an even grid in their area
    const items = [];
    const perArea = {};
    const lit = new Set();
    for (const eid of viewEntities(hass, exclude)) {
      const area = entityArea(hass, eid);
      const st = hass.states[eid];
      if (area && entityType(hass, eid) === "light" && st.state === "on") lit.add(area);
      if (!shown(eid)) continue;
      if (floor.pins[eid]) continue;
      if (!area || !planAreas.has(area)) continue;
      (perArea[area] = perArea[area] || []).push({ kind: "entity", eid });
    }
    for (const [eid, pin] of Object.entries(floor.pins)) {
      if (hass.states[eid] && shown(eid) && !exclude.entities.includes(eid)) items.push({ kind: "entity", eid, ...pinPos(floor, pin), size: ICON_PX });
    }
    if (live && filters.includes("scanners")) {
      for (const sc of live.scanners || []) {
        if (planAreas.has(sc.area)) (perArea[sc.area] = perArea[sc.area] || []).push({ kind: "scanner", scanner: sc });
      }
    }
    const roomBox = {};
    for (const a of floor.areas) {
      const r = largest(a.rects);
      if (!r) continue;
      roomBox[a.area_id] = r;
      const list = (perArea[a.area_id] || []).sort((x, y) => {
        const gx = x.kind === "scanner" ? "z" : viewGroup(hass, x.eid);
        const gy = y.kind === "scanner" ? "z" : viewGroup(hass, y.eid);
        const nx = x.kind === "scanner" ? x.scanner.name : entityName(hass, x.eid);
        const ny = y.kind === "scanner" ? y.scanner.name : entityName(hass, y.eid);
        return gx.localeCompare(gy) || nx.localeCompare(ny);
      });
      const band = Math.min(label * 1.6, r.h * 0.3);
      const pad = Math.min(0.1, r.w * 0.05);
      const g = gridLayout(list.length, { x: r.x + pad, y: r.y + band, w: r.w - 2 * pad, h: r.h - band - pad });
      const size = Math.max(14, Math.min(ICON_PX, g.cell * pxPerM * 0.82));
      list.forEach((it, i) => items.push({ ...it, ...g.points[i], size }));
    }

    // persons, guests and tracked devices
    const zone = floor.virtual_zones.length ? largest(floor.virtual_zones[0].rects) : null;
    const house = bbox(floor.outline) || bbox(floor.areas.flatMap((a) => a.rects.flatMap((r) => [[r.x, r.y], [r.x + r.w, r.y + r.h]])));
    const centre = house ? { x: house.x + house.w / 2, y: house.y + house.h / 2 } : { x: vb.w / 2, y: vb.h / 2 };
    const zc = zone ? { x: zone.x + zone.w / 2, y: zone.y + zone.h / 2 } : null;
    const persons = [];
    const devices = [];
    const away = [];
    const atRoom = {};
    const atHome = [];
    const showP = filters.includes("persons");
    const showD = filters.includes("devices");
    if (live) {
      const sorted = [...live.persons].sort((a, b) => a.id.localeCompare(b.id));
      for (const p of showP ? sorted : []) {
        if (p.state === "room" && roomBox[p.area]) (atRoom[p.area] = atRoom[p.area] || []).push({ kind: "person", p });
        else if (p.state === "room" || p.state === "home" || p.state === "unknown") atHome.push({ kind: "person", p });
        else if (p.state === "leaving" && zc && house) persons.push({ p, ...edgeToward(house, zc), edge: true, size: AVATAR_PX });
        else if (p.state === "arriving" && zone) persons.push({ p, ...edgeToward(zone, centre), edge: true, size: AVATAR_PX });
        else away.push({ kind: "person", p });
      }
      if (showP && live.guests && live.guests.count > 0) atHome.push({ kind: "guests", n: live.guests.count });
      const devs = [...(live.devices || [])].sort((a, b) => a.id.localeCompare(b.id));
      for (const d of showD ? devs : []) {
        if (d.state === "home" && roomBox[d.area]) (atRoom[d.area] = atRoom[d.area] || []).push({ kind: "device", d });
        else if (d.state === "home") atHome.push({ kind: "device", d });
        else away.push({ kind: "device", d });
      }
    }
    const avatarM = AVATAR_PX / pxPerM;
    const place = (list, c) => {
      const ps = list.filter((x) => x.kind !== "device");
      const ds = list.filter((x) => x.kind === "device");
      fan(c, ps.length, avatarM * 1.05).forEach((pt, i) => push(ps[i], pt, AVATAR_PX));
      const dy = ps.length ? avatarM * (ps.length > 1 ? 1.25 : 0.85) : 0;
      const step = (DEVICE_PX * 1.2) / pxPerM;
      ds.forEach((x, i) => push(x, { x: c.x + (i - (ds.length - 1) / 2) * step, y: c.y + dy }, DEVICE_PX));
    };
    const push = (x, pt, size) => {
      if (x.kind === "device") devices.push({ d: x.d, ...pt, size });
      else if (x.kind === "guests") persons.push({ guests: x.n, ...pt, size });
      else persons.push({ p: x.p, ...pt, size });
    };
    for (const [area, list] of Object.entries(atRoom)) {
      const r = roomBox[area];
      place(list, { x: r.x + r.w / 2, y: r.y + r.h / 2 });
    }
    if (atHome.length) place(atHome, centre);
    const showZone = !!zone && (showP || showD);
    if (zone && away.length) {
      const band = Math.min(label * 1.6, zone.h * 0.3);
      const g = gridLayout(away.length, { x: zone.x, y: zone.y + band, w: zone.w, h: zone.h - band });
      const px = Math.max(16, Math.min(AVATAR_PX, g.cell * pxPerM * 0.7));
      away.forEach((x, i) => push(x, g.points[i], x.kind === "device" ? Math.min(px, DEVICE_PX + 4) : px));
    }
    // unknown is never away: such a person stays in the house, greyed (a device in the zone, marked unknown)
    for (const p of persons) p.away = !!p.p && !["room", "home", "unknown"].includes(p.p.state);
    for (const d of devices) d.away = d.d.state === "away";

    // a thin line from a device to its person (both on the plan)
    const lines = [];
    if (this._config.device_lines !== false) {
      for (const d of devices) {
        const owner = persons.find((p) => p.p && p.p.id === d.d.person);
        if (owner && Math.hypot(owner.x - d.x, owner.y - d.y) > 0.01) lines.push({ a: owner, b: d });
      }
    }
    const occupied = new Set(live ? Object.entries(live.areas).filter(([, a]) => a.occupied).map(([id]) => id) : []);
    const mode = this._config.area_colors || "both";
    return {
      items,
      persons,
      devices,
      lines,
      showZone,
      noZoneAway: !zone ? away : [],
      alarmCfg,
      panel,
      room: (aid) =>
        `${(mode === "both" || mode === "lights") && lit.has(aid) ? "lit" : ""} ${
          (mode === "both" || mode === "presence") && occupied.has(aid) ? "occupied" : ""
        }`,
    };
  }

  /** The HTML layer of the view: entity icons, persons, devices, the alarm panel tile. */
  _renderLayer(m, vb) {
    const pos = (x, y) => `left:${((x - vb.x) / vb.w) * 100}%;top:${((y - vb.y) / vb.h) * 100}%`;
    const colors = this._alarmColors;
    const panel = m.panel;
    return html`<div class="pins">
        ${m.items.map((it) => {
          if (it.kind === "scanner") {
            return html`<div class="pin item scanner" style="${pos(it.x, it.y)};--s:${it.size}px" title=${it.scanner.name}>
              <ha-icon icon="mdi:bluetooth"></ha-icon>
            </div>`;
          }
          const st = this.hass.states[it.eid];
          const color = stateColor(st);
          const alarm = m.alarmCfg ? alarmStatus(m.alarmCfg[it.eid], panel, st) : null;
          const cls = alarm
            ? `alarm ${alarm.monitored ? "mon" : "idle"} ${alarm.bypassed ? "bypassed" : ""} ${alarm.alert ? "alert" : ""}`
            : "";
          const pend = this._pending[it.eid];
          const busy = !!(pend && st && st.last_updated === pend.since && Date.now() - pend.at < PENDING_MS);
          const name = entityName(this.hass, it.eid);
          return html`<div
            class="pin item ${color ? "on" : ""} ${cls} ${st && st.state === "unavailable" ? "unavail" : ""} ${busy ? "pending" : ""}"
            role="button"
            tabindex="0"
            aria-label=${`${name}: ${st ? this.hass.formatEntityState?.(st) || st.state : "?"}`}
            aria-busy=${busy ? "true" : "false"}
            @keydown=${(e) => this._itemKey(e, it.eid)}
            style="${pos(it.x, it.y)};--s:${it.size}px;${color ? `--c:${color}` : ""}${alarm && !alarm.bypassed ? `;--ring:${ringGradient(alarm.modes, colors)}` : ""}"
            data-eid=${it.eid}
            title=${`${name}: ${st ? this.hass.formatEntityState?.(st) || st.state : "?"}`}
            @pointerdown=${(e) => this._itemDown(e, it.eid)}
            @pointerup=${(e) => this._itemUp(e, it.eid)}
            @pointerleave=${this._itemCancel}
            @contextmenu=${(e) => e.preventDefault()}
          >
            ${alarm ? html`<span class="ring"></span>` : nothing}
            ${st ? html`<ha-state-icon .hass=${this.hass} .stateObj=${st}></ha-state-icon>` : html`<span>?</span>`}
          </div>`;
        })}
        ${m.devices.map(
          (d) => html`<div class="pin device ${d.away ? "away" : ""} ${d.d.state === "unknown" ? "unknown" : ""}"
            style="${pos(d.x, d.y)};--s:${d.size}px" data-device=${d.d.id}
            title=${`${d.d.name}${d.d.zone ? ` – ${d.d.zone}` : ""}`}>
            <ha-icon icon=${DEVICE_ICONS[d.d.kind] || DEVICE_ICONS.phone}></ha-icon>
            ${d.d.state === "unknown" ? html`<span class="under">${this._t("unknown")}</span>` : nothing}
          </div>`,
        )}
        ${m.persons.map((p) =>
          p.guests
            ? html`<div class="avatar guests" style="${pos(p.x, p.y)};--s:${p.size}px" title=${this._t("guests", { n: p.guests })}>
                +${p.guests}
              </div>`
            : html`<div
                class="avatar ${p.away ? "away" : ""} ${p.edge ? "edge" : ""} state-${p.p.state}"
                style="${pos(p.x, p.y)};--s:${p.size}px"
                data-person=${p.p.id}
                title=${p.p.name}
                role="button"
                tabindex="0"
                aria-label=${p.p.name}
                aria-haspopup="dialog"
                @click=${() => (this._personSel = p.p.id)}
                @keydown=${(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    this._personSel = p.p.id;
                  }
                }}
              >
                ${p.p.picture ? html`<img src=${p.p.picture} alt="" />` : html`<span>${initials(p.p.name)}</span>`}
                ${p.p.state === "unknown"
                  ? html`<span class="under">${this._t("unknown")}</span>`
                  : nothing}
                ${p.away || p.edge
                  ? html`<span class="under">${p.p.zone || this._t(p.p.state === "away" ? "away_state" : p.p.state)}</span>`
                  : nothing}
              </div>`,
        )}
      </div>
      ${panel
        ? html`<button class="alarm-tile state-${panel.state}" @click=${() => this._moreInfo(panel.entity_id)}
            title=${entityName(this.hass, panel.entity_id)}>
            <ha-state-icon .hass=${this.hass} .stateObj=${panel}></ha-state-icon>
            <span>${panel.state === "disarmed" ? this._t("alarm_disarmed") : panel.state.replace(/^armed_/, "").replace("_", " ")}</span>
          </button>`
        : nothing}`;
  }

  /** Without an away zone in the plan: who is away as a row under it. */
  _renderAwayList(floor) {
    if (floor.virtual_zones.length || !this._live || !this._live.loaded || !this._activeFilters.includes("persons")) return nothing;
    const away = this._live.persons.filter((p) => !["room", "home", "unknown"].includes(p.state));
    if (!away.length) return nothing;
    return html`<div class="away-row">
      ${away.map(
        (p) => html`<button class="chip person-chip" data-person=${p.id} @click=${() => (this._personSel = p.id)}>
          ${p.name}: ${p.zone || this._t(p.state === "away" ? "away_state" : p.state)}
        </button>`,
      )}
    </div>`;
  }

  _renderLegend() {
    if (!this._alarmo) return nothing;
    const used = new Set();
    for (const cfg of Object.values(this._alarmo)) {
      for (const m of cfg.modes || []) used.add(m.replace(/^armed_/, ""));
      if (cfg.always_on) used.add("always_on");
    }
    if (!used.size) return nothing;
    const colors = this._alarmColors;
    return html`<div class="legend">
      ${[...used].map((m) => html`<span><i style="background:${colors[m] || "#888"}"></i>${this._t(`m_${m}`)}</span>`)}
    </div>`;
  }

  _renderPerson() {
    const p = this._live && this._live.loaded && this._live.persons.find((x) => x.id === this._personSel);
    if (!p) return nothing;
    const devices = (this._live.devices || []).filter((d) => d.person === p.id);
    const where = p.state === "room" ? this._areaName(p.area) : p.zone || this._t(p.state === "away" ? "away_state" : p.state);
    return this._renderSheet(html`<div class="popup person-panel">
      <div class="popup-head">
        ${p.picture ? html`<img class="face" src=${p.picture} alt="" />` : html`<span class="face">${initials(p.name)}</span>`}
        <div><b>${p.name}</b><div class="where">${where}</div></div>
      </div>
      <div>${p.reason}</div>
      ${p.probability == null
        ? nothing
        : html`<div class="meter" role="meter" aria-valuemin="0" aria-valuemax="100" aria-valuenow=${p.probability}
            aria-label=${this._t("probability")}><i style="width:${Math.max(0, Math.min(100, p.probability))}%"></i></div>`}
      <div class="muted">${this._t("probability")}: ${p.probability == null ? "–" : `${p.probability} %`} · ${this._t("confidence")}: ${p.confidence}</div>
      ${p.room_source
        ? html`<div>Room: ${p.room_source}${p.room_confidence != null ? ` (${Math.round(p.room_confidence * 100)} %)` : ""}</div>`
        : nothing}
      ${p.sources && p.sources.length ? html`<div>${this._t("sources")}: ${p.sources.join(", ")}</div>` : nothing}
      ${devices.length
        ? html`<div>${this._t("devices")}:
            ${devices.map(
              (d) => html`<span class="tag">${d.name}: ${d.state === "home" ? (d.area ? this._areaName(d.area) : this._t("home")) : d.zone || this._t(d.state === "away" ? "away_state" : d.state)}</span> `,
            )}</div>`
        : nothing}
      <div class="toolbar actions">
        ${p.entity_id ? html`<button class="small" @click=${() => this._moreInfo(p.entity_id)}>${this._t("more_info")}</button>` : nothing}
        <button class="small" @click=${() => (this._personSel = null)}>${this._t("close")}</button>
      </div>
    </div>`, p.name);
  }

  _moreInfo(entityId) {
    this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true }));
  }

  _toast(message) {
    this.dispatchEvent(new CustomEvent("hass-notification", { detail: { message }, bubbles: true, composed: true }));
  }

  _itemDown(ev, eid) {
    ev.preventDefault();
    this._itemCancel();
    this._press = { eid, long: false, timer: window.setTimeout(() => {
      if (this._press && this._press.eid === eid) {
        this._press.long = true;
        this._haptic("medium");
        this._moreInfo(eid);
      }
    }, LONG_PRESS_MS) };
  }

  _itemUp(ev, eid) {
    const press = this._press;
    this._itemCancel();
    if (!press || press.eid !== eid || press.long) return;
    this._activate(eid);
  }

  /** Tap or Enter: toggle what may be toggled, otherwise the details. */
  _activate(eid) {
    const domain = eid.split(".")[0];
    if (!TOGGLE_DOMAINS.includes(domain)) {
      this._moreInfo(eid);
      return;
    }
    const st = this.hass.states[eid];
    this._haptic("light");
    this._pending = { ...this._pending, [eid]: { since: st && st.last_updated, at: Date.now() } };
    window.setTimeout(() => {
      const { [eid]: _done, ...rest } = this._pending;
      this._pending = rest;
    }, PENDING_MS);
    Promise.resolve(this.hass.callService(domain, "toggle", { entity_id: eid })).catch((err) => {
      this._haptic("failure");
      this._toast((err && err.message) || String(err));
    });
  }

  _itemKey(ev, eid) {
    if (ev.key === "Enter" && ev.shiftKey) {
      ev.preventDefault();
      this._moreInfo(eid);
    } else if (ev.key === "Enter" || ev.key === " ") {
      ev.preventDefault();
      this._activate(eid);
    } else if (ev.key === "ContextMenu") {
      ev.preventDefault();
      this._moreInfo(eid);
    }
  }

  _itemCancel() {
    if (this._press) window.clearTimeout(this._press.timer);
    this._press = null;
  }

  _lightsOffParams() {
    // only the floor shown (NO_FLOOR: the areas without a floor) – never the whole house from one floor's plan
    const params = { floor_id: this._floorId || NO_FLOOR };
    const cfg = this._config.lights_off_options || {};
    for (const k of ["exclude_areas", "exclude_labels", "grace_minutes", "include_outdoor"]) if (cfg[k] != null) params[k] = cfg[k];
    return params;
  }

  async _callLightsOff(dryRun, only) {
    const data = { ...this._lightsOffParams(), dry_run: dryRun };
    if (only) data.entity_id = only; // never more than the user confirmed
    const res = await this.hass.callWS({
      type: "call_service",
      domain: "homepresence",
      service: "lights_off_unoccupied",
      service_data: data,
      return_response: true,
    });
    return res.response;
  }

  async _lightsOffPreview() {
    this._lightsOff = { busy: true };
    try {
      this._lightsOff = { plan: await this._callLightsOff(true) };
    } catch (err) {
      this._lightsOff = null;
      this._toast((err && err.message) || String(err));
    }
  }

  async _lightsOffGo() {
    this._lightsOff = { ...this._lightsOff, busy: true };
    try {
      const confirmed = this._lightsOff.plan.off.flatMap((a) => a.lights);
      const res = await this._callLightsOff(false, confirmed);
      this._haptic("success");
      this._toast(this._t("lights_off_done", { n: res.count }));
    } catch (err) {
      this._haptic("failure");
      this._toast((err && err.message) || String(err));
    }
    this._lightsOff = null;
  }

  _renderLightsOff() {
    const plan = this._lightsOff.plan;
    return this._renderSheet(html`<div class="popup lights-off-panel">
      <div class="popup-head"><b>${this._t("lights_off_title")}</b></div>
      ${plan.count
        ? html`<div>${this._t("lights_off_will")}</div>
            <ul class="plain">
              ${plan.off.map(
                (a) => html`<li><b>${this._areaName(a.area_id)}</b>: ${a.lights.map((e) => entityName(this.hass, e)).join(", ")}</li>`,
              )}
            </ul>`
        : html`<div>${this._t("lights_off_none")}</div>`}
      ${plan.skipped.length
        ? html`<div class="hint">${this._t("lights_off_stay")}
            ${plan.skipped.map((s) => `${this._areaName(s.area_id)} (${this._t(`r_${s.reason}`)})`).join(" · ")}</div>`
        : nothing}
      <div class="toolbar actions">
        <button class="small" @click=${() => (this._lightsOff = null)}>${this._t("cancel")}</button>
        ${plan.count
          ? html`<button class="small primary confirm" ?disabled=${this._lightsOff.busy} @click=${this._lightsOffGo}>
              ${this._t("lights_off_go", { n: plan.count })}
            </button>`
          : nothing}
      </div>
    </div>`, this._t("lights_off_title"));
  }

  _renderPlan(floor, editing) {
    const ext = extentOf(floor, this._bgSize);
    const w = editing ? Math.max(ext.w + 4, MIN_EXTENT.w) : Math.max(ext.w, 1);
    const h = editing ? Math.max(ext.h + 4, MIN_EXTENT.h) : Math.max(ext.h, 1);
    const pad = editing ? 1 : 0.3;
    const vb = { x: -pad, y: -pad, w: w + 2 * pad, h: h + 2 * pad };
    const g = this._grid;
    const bg = floor.background;
    const sel = this._sel;
    const label = Math.max(0.3, Math.min(0.5, Math.max(w, h) / 40));
    const wall = Math.max(0.05, floor.room_gap == null ? DEFAULT_GAP : floor.room_gap);
    const calib = !editing && this._calib;
    const m = editing || calib || !this.hass ? null : this._viewModel(floor, vb, label);
    return html`
      <div
        class="plan-wrap ${editing ? "editing" : "view"} ${calib ? "calibrating" : ""}"
        @click=${calib ? this._calibTap : null}
        style="aspect-ratio: ${vb.w} / ${vb.h}; width: min(100%, calc(75vh * ${vb.w / vb.h}));"
        tabindex=${editing ? 0 : -1}
        @pointerdown=${editing ? this._down : null}
        @pointermove=${editing ? this._move : null}
        @pointerup=${editing ? this._up : null}
        @pointercancel=${editing ? this._up : null}
        @keydown=${editing ? this._key : null}
      >
      <svg class="plan" viewBox="${vb.x} ${vb.y} ${vb.w} ${vb.h}" preserveAspectRatio="none">
        ${editing
          ? svg`<defs>
              <pattern id="hp-grid" width=${g} height=${g} patternUnits="userSpaceOnUse">
                <path d="M ${g} 0 L 0 0 0 ${g}" class="grid" />
              </pattern>
              <pattern id="hp-grid-m" width="1" height="1" patternUnits="userSpaceOnUse">
                <rect width="1" height="1" fill="url(#hp-grid)" /><path d="M 1 0 L 0 0 0 1" class="grid-m" />
              </pattern>
            </defs>
            <rect x="0" y="0" width=${w} height=${h} fill="url(#hp-grid-m)" />`
          : nothing}
        ${bg && bg.url && this._bgSize && this._bgHref
          ? (() => {
              const pl = bgPlace(bg, this._bgSize);
              return svg`<image href=${this._bgHref || ""} x="0" y="0" width=${pl.w} height=${pl.h}
                transform=${pl.transform} opacity=${bg.opacity} preserveAspectRatio="none" />`;
            })()
          : nothing}
        ${floor.outline.length >= 2
          ? svg`<polygon class="outline" points=${floor.outline.map((p) => p.join(",")).join(" ")} />`
          : nothing}
        ${(m ? (m.showZone ? floor.virtual_zones.slice(0, 1) : []) : floor.virtual_zones).map((z, gi) =>
          z.rects.map(
            (r, ri) => svg`<rect class="zone ${sel && sel.group === "zone" && sel.gi === gi && sel.ri === ri ? "sel" : ""}"
              x=${r.x} y=${r.y} width=${r.w} height=${r.h} data-kind="rect" data-group="zone" data-gi=${gi} data-ri=${ri} />`,
          ),
        )}
        ${floor.areas.map((a, gi) => {
          // a room reaches to the middle of its inner walls: two neighbours share one thick wall line
          const half = a.outdoor ? 0 : wall / 2;
          const grown = a.rects.map((r) => ({ x: r.x - half, y: r.y - half, w: r.w + 2 * half, h: r.h + 2 * half }));
          return svg`<g class="room ${a.outdoor ? "outdoor" : ""} ${m ? m.room(a.area_id) : ""} ${
            calib && !a.outdoor && !calib.coverage[a.area_id] ? "uncovered" : ""
          }">
            <g class="room-fill">
              ${grown.map(
                (r, ri) => svg`<rect x=${r.x} y=${r.y} width=${r.w} height=${r.h}
                  data-kind="rect" data-group="area" data-gi=${gi} data-ri=${ri} />`,
              )}
            </g>
            <path class="room-edge" d=${unionEdges(grown)} stroke-width=${a.outdoor ? 0.06 : wall} />
          </g>`;
        })}
        ${sel && sel.group === "area" && floor.areas[sel.gi] && floor.areas[sel.gi].rects[sel.ri]
          ? (() => {
              const r = floor.areas[sel.gi].rects[sel.ri];
              return svg`<rect class="sel-rect" x=${r.x} y=${r.y} width=${r.w} height=${r.h} />`;
            })()
          : nothing}
        ${floor.areas.map((a) => {
          const r = largest(a.rects);
          // the view keeps the middle of a room for its icons and persons: the name goes to the top
          const y = m ? r.y + Math.min(label * 0.85, r.h * 0.15) : r.y + r.h / 2;
          const size = m ? Math.min(label, r.h * 0.2) : label;
          return svg`<text class="label" x=${r.x + r.w / 2} y=${y} font-size=${size}>${this._areaName(a.area_id)}</text>`;
        })}
        ${(m ? (m.showZone ? floor.virtual_zones.slice(0, 1) : []) : floor.virtual_zones).map((z) => {
          const r = largest(z.rects);
          const y = m ? r.y + Math.min(label * 0.85, r.h * 0.15) : r.y + r.h / 2;
          return svg`<text class="label zone-label" x=${r.x + r.w / 2} y=${y} font-size=${label}>${this._t("away")}</text>`;
        })}
        ${!m || this._activeFilters.includes("opening") ? this._renderOpenings(floor) : nothing}
        ${calib ? this._renderSamples(label) : nothing}
        ${m ? m.lines.map((l) => svg`<line class="device-line" x1=${l.a.x} y1=${l.a.y} x2=${l.b.x} y2=${l.b.y} />`) : nothing}
        ${editing ? this._renderEditOverlay(floor, label) : nothing}
      </svg>
      ${m ? this._renderLayer(m, vb) : calib ? nothing : this._renderPins(floor, vb, editing)}
      </div>
    `;
  }

  /** Windows and doors as a bar along their wall (below their icon). */
  _renderOpenings(floor) {
    if (!this.hass) return nothing;
    return Object.entries(floor.pins)
      .filter(([eid]) => isOpening(this.hass, eid))
      .map(([eid, pin]) => {
        const p = pinPos(floor, pin);
        const a = (p.angle * Math.PI) / 180;
        const dx = (Math.cos(a) * OPENING_BAR_M) / 2;
        const dy = (Math.sin(a) * OPENING_BAR_M) / 2;
        const open = this.hass.states[eid] && ["on", "open", "opening", "unlocked"].includes(this.hass.states[eid].state);
        return svg`<line class="opening ${open ? "open" : ""}" x1=${p.x - dx} y1=${p.y - dy} x2=${p.x + dx} y2=${p.y + dy} />`;
      });
  }

  /** Pinned entities as icons in an HTML layer over the plan (same coordinates, in % of the view box). */
  _renderPins(floor, vb, editing) {
    if (!this.hass) return nothing;
    const items = Object.entries(floor.pins).map(([eid, pin]) => ({ eid, ...pinPos(floor, pin) }));
    if (this._ghost) items.push({ eid: this._ghost.eid, ghost: true, ...this._ghost });
    return html`<div class="pins">
      ${items.map((it) => {
        const st = this.hass.states[it.eid];
        const left = ((it.x - vb.x) / vb.w) * 100;
        const top = ((it.y - vb.y) / vb.h) * 100;
        const rot = isOpening(this.hass, it.eid) ? it.angle || 0 : 0;
        return html`<div
          class="pin ${it.ghost ? "ghost" : ""} ${this._pinSel === it.eid && !it.ghost ? "sel" : ""} ${editing ? "edit" : ""}"
          style="left:${left}%;top:${top}%;transform:translate(-50%,-50%) rotate(${rot}deg)"
          data-kind=${it.ghost ? "" : "pin"}
          data-eid=${it.eid}
          title=${entityName(this.hass, it.eid)}
        >
          ${st ? html`<ha-state-icon .hass=${this.hass} .stateObj=${st}></ha-state-icon>` : html`<span>?</span>`}
        </div>`;
      })}
    </div>`;
  }

  _renderEditOverlay(floor, label) {
    const out = [];
    const hr = Math.max(0.15, label * 0.45);
    if (this._tool === "outline" || this._tool === "select") {
      floor.outline.forEach(([x, y], vi) =>
        out.push(svg`<circle class="vertex ${vi === 0 && this._tool === "outline" ? "first" : ""}" cx=${x} cy=${y} r=${hr}
          data-kind="vertex" data-vi=${vi} />`),
      );
    }
    if (this._tool === "outline" && floor.outline.length >= 1 && floor.outline.length < 3) {
      out.push(svg`<polyline class="outline-open" points=${floor.outline.map((p) => p.join(",")).join(" ")} />`);
    }
    const r = this._selRect();
    if (r && ["select", "rect", "away"].includes(this._tool)) {
      for (const [c, x, y] of [
        ["nw", r.x, r.y],
        ["ne", r.x + r.w, r.y],
        ["sw", r.x, r.y + r.h],
        ["se", r.x + r.w, r.y + r.h],
      ]) {
        out.push(svg`<circle class="handle" cx=${x} cy=${y} r=${hr} data-kind="handle" data-corner=${c} />`);
      }
    }
    if (this._tool === "scale" && this._measure) {
      const { a, b } = this._measure;
      const len = Math.hypot(b.x - a.x, b.y - a.y);
      out.push(svg`<line class="measure" x1=${a.x} y1=${a.y} x2=${b.x} y2=${b.y} />
        <circle class="measure-end" cx=${a.x} cy=${a.y} r=${hr * 0.7} />
        <circle class="measure-end" cx=${b.x} cy=${b.y} r=${hr * 0.7} />
        <text class="measure-label" x=${(a.x + b.x) / 2} y=${(a.y + b.y) / 2 - hr * 1.5} font-size=${label}>${len.toFixed(2)} m</text>`);
    }
    if (this._preview) {
      const p = this._preview;
      out.push(svg`<rect class="preview" x=${p.x} y=${p.y} width=${p.w} height=${p.h} />`);
    }
    return out;
  }

  _renderEditor() {
    const d = this._draft;
    const floors = [...this._meta.floors.map((f) => f.floor_id), NO_FLOOR];
    const here = this._meta.areas.filter((a) => a.floor_id === this._floorId);
    const others = this._meta.areas.filter((a) => a.floor_id !== this._floorId);
    const drawn = new Set(d.areas.map((a) => a.area_id));
    const sel = this._selRect();
    const selGroup = this._sel && this._sel.group === "area" ? d.areas[this._sel.gi] : null;
    const bg = d.background;
    const opt = (a) =>
      html`<option value=${a.area_id} ?selected=${a.area_id === this._areaId}>
        ${a.name}${drawn.has(a.area_id) ? ` ✓` : ""}
      </option>`;
    return html`
      <div class="toolbar">
        <label>${this._t("floor")}
          <select @change=${this._pickFloor}>
            ${floors.map((f) => html`<option value=${f} ?selected=${f === this._floorId}>${this._floorName(f)}</option>`)}
          </select>
        </label>
        <label>${this._t("grid")}
          <select @change=${(e) => (this._grid = Number(e.target.value))}>
            ${[0.25, 0.5].map((g) => html`<option value=${g} ?selected=${g === this._grid}>${g} m</option>`)}
          </select>
        </label>
        <label>${this._t("room_gap")}
          <input class="gap" type="number" min="0" max="1" step="0.01" .value=${String(this._gap())}
            @change=${(e) => this._setGap(e.target.value)} /> m
        </label>
        ${this._revs[this._floorId] ? html`<span class="rev">${this._t("version")} ${this._revs[this._floorId]}</span>` : nothing}
        ${this._dirty ? html`<span class="dirty">● ${this._t("unsaved")}</span>` : nothing}
        <span class="spacer"></span>
        <button class=${this._history ? "on" : ""} @click=${this._toggleHistory}>${this._t("history")}</button>
        <button @click=${this._cancel}>${this._t("cancel")}</button>
        <button class="primary" @click=${this._save}>${this._t("save")}</button>
      </div>
      ${this._msg ? html`<div class="msg ${this._msg.error ? "error" : "ok"}">${this._msg.text}</div>` : nothing}
      ${this._history ? this._renderHistory() : nothing}
      <div class="toolbar tools">
        ${["select", "outline", "rect", "away", "scale", "place"].map(
          (t) => html`<button class="tool ${this._tool === t ? "on" : ""}" @click=${() => this._setTool(t)}>
            ${this._t(`t_${t}`)}
          </button>`,
        )}
      </div>
      ${this._tool === "rect"
        ? html`<div class="toolbar">
            <button class="small" @click=${this._evenGaps}>${this._t("even_gaps")}</button>
            <label>${this._t("area")}
              <select @change=${this._pickArea}>
                ${here.map(opt)}
                ${others.length ? html`<optgroup label=${this._t("other_areas")}>${others.map(opt)}</optgroup>` : nothing}
              </select>
            </label>
          </div>`
        : nothing}
      ${this._tool === "scale" && this._measure && !this._drag
        ? html`<div class="toolbar">
            <span>${this._t("line")}: ${this._measureLength().toFixed(2)} m</span>
            <label>${this._t("real_length")}
              <input class="len" type="number" min="0.1" step="0.01" .value=${this._realLength || ""}
                @input=${(e) => (this._realLength = e.target.value)} @keydown=${(e) => e.key === "Enter" && this._applyScale()} />
              m</label>
            <button class="small primary" ?disabled=${!(Number(this._realLength) > 0)} @click=${this._applyScale}>${this._t("apply")}</button>
          </div>`
        : nothing}
      ${this._tool === "outline"
        ? html`<div class="toolbar">
            <button class="small" @click=${this._undoPoint} ?disabled=${!d.outline.length}>${this._t("undo_point")}</button>
            <button class="small" @click=${this._clearOutline} ?disabled=${!d.outline.length}>${this._t("clear_outline")}</button>
          </div>`
        : nothing}
      <div class="hint">${this._armed ? this._t("armed") : this._t(`hint_${this._tool}`)}</div>
      <div class="work">
        <div class="canvas">${this._renderPlan(d, true)}</div>
        ${this._tool === "place" ? this._renderEntityList() : nothing}
      </div>
      ${this._pinSel && d.pins[this._pinSel]
        ? html`<div class="panel">
            <b>${this._t("selected")}:</b> ${entityName(this.hass, this._pinSel)}
            ${d.pins[this._pinSel].wall ? html`<span class="muted">(${this._t("on_wall")})</span>` : nothing}
            <button class="small danger" @click=${this._unpin}>${this._t("unpin")}</button>
          </div>`
        : nothing}
      ${sel
        ? html`<div class="panel">
            <b>${this._t("selected")}:</b>
            ${selGroup ? this._areaName(selGroup.area_id) : this._t("away")}
            ${["x", "y", "w", "h"].map(
              (k) => html`<label class="num">${k}
                <input type="number" step=${this._grid} .value=${String(sel[k])}
                  @change=${(e) => this._setRect(k, e.target.value)} /></label>`,
            )}
            ${selGroup
              ? html`<label class="check"><input type="checkbox" .checked=${selGroup.outdoor}
                  @change=${(e) => this._setOutdoor(e.target.checked)} />${this._t("outdoor")}</label>`
              : nothing}
            <button class="small danger" @click=${this._removeSel}>${this._t("remove")}</button>
          </div>`
        : nothing}
      ${this._renderImport()}
      <details class="panel" ?open=${!!bg.url}>
        <summary>${this._t("background")}</summary>
        <div class="toolbar">
          <label class="filebtn ${this._busy ? "busy" : ""}">${this._busy ? this._t("uploading") : this._t("upload_bg")}
            <input type="file" accept="image/png,image/jpeg,image/webp,image/svg+xml,.svg" ?disabled=${this._busy}
              @change=${this._uploadBg} />
          </label>
          ${bg.url
            ? html`<button class="small rotate-bg" @click=${this._rotateBg}>${this._t("rotate")} (${bg.rotation || 0}°)</button>
                <button class="small danger" @click=${() => this._setBg("url", "")}>${this._t("remove")}</button>`
            : nothing}
        </div>
        <label class="wide">${this._t("bg_url")}
          <input type="text" .value=${bg.url || ""} placeholder="/local/plan.png" @change=${(e) => this._setBg("url", e.target.value)} />
        </label>
        ${[
          ["x", "x", 0.1],
          ["y", "y", 0.1],
          ["scale", this._t("bg_scale"), 0.01],
          ["opacity", this._t("bg_opacity"), 0.05],
        ].map(
          ([k, name, step]) => html`<label class="num">${name}
            <input type="number" step=${step} .value=${String(bg[k])} @change=${(e) => this._setBg(k, e.target.value)} />
          </label>`,
        )}
      </details>
      <div class="toolbar actions">
        ${this._map.floors[this._floorId]
          ? html`<button class="danger" @click=${this._deleteFloor}>${this._t("delete_floor")}</button>`
          : nothing}
      </div>
    `;
  }

  _renderHistory() {
    const versions = this._history.versions;
    if (!versions) return html`<div class="history"><div class="hint">${this._t("loading")}</div></div>`;
    if (!versions.length) return html`<div class="history"><div class="hint">${this._t("no_versions")}</div></div>`;
    const current = this._revs[this._floorId];
    return html`<ul class="history">
      ${versions.map(
        (v) => html`<li>
          <span class="v">${this._t("version")} ${v.rev}</span>
          <span class="when">${new Date(v.saved_at).toLocaleString()}</span>
          <span class="what">${this._t("v_areas")}: ${v.areas} · ${this._t("v_pins")}: ${v.pins}</span>
          ${v.deleted ? html`<span class="tag danger">${this._t("deleted")}</span>` : nothing}
          ${v.rev === current && !v.deleted ? html`<span class="tag">${this._t("current")}</span>` : nothing}
          <button class="small" @click=${() => this._loadVersion(v.rev)}>${this._t("load")}</button>
        </li>`,
      )}
    </ul>`;
  }

  async _toggleHistory() {
    if (this._history) {
      this._history = null;
      return;
    }
    this._history = { versions: null };
    try {
      const res = await this.hass.callWS({ type: `${WS}/history`, floor_id: this._floorId });
      this._history = { versions: res.versions };
    } catch (err) {
      this._history = null;
      this._msg = { text: (err && err.message) || String(err), error: true };
    }
  }

  async _loadVersion(rev) {
    if (this._dirty && !confirm(this._t("confirm_discard"))) return;
    try {
      const res = await this.hass.callWS({ type: `${WS}/version`, floor_id: this._floorId, rev });
      this._draft = { ...emptyFloor(), ...clone(res.floor) };
      this._sel = null;
      this._pinSel = null;
      this._armed = null;
      this._history = null;
      this._dirty = true;
      this._msg = { text: this._t("loaded", { rev }) };
      this._loadBg(this._draft.background.url);
    } catch (err) {
      this._msg = { text: (err && err.message) || String(err), error: true };
    }
  }

  _renderEntityList() {
    const hass = this.hass;
    const pins = this._draft.pins;
    const area = this._listArea || this._areaId;
    const q = this._search.trim().toLowerCase();
    const list = placeable(hass)
      .filter((eid) => this._allAreas || entityArea(hass, eid) === area)
      .filter((eid) => this._type === "all" || entityType(hass, eid) === this._type)
      .filter((eid) => !q || eid.includes(q) || entityName(hass, eid).toLowerCase().includes(q))
      .sort((a, b) => entityName(hass, a).localeCompare(entityName(hass, b)))
      .slice(0, 300);
    const areas = this._meta.areas;
    return html`<div class="entities">
      <div class="toolbar">
        <select ?disabled=${this._allAreas} @change=${(e) => (this._listArea = e.target.value)}>
          ${areas.map((a) => html`<option value=${a.area_id} ?selected=${a.area_id === area}>${a.name}</option>`)}
        </select>
        <label class="check"><input type="checkbox" .checked=${this._allAreas}
          @change=${(e) => (this._allAreas = e.target.checked)} />${this._t("all_areas")}</label>
      </div>
      <div class="chips">
        ${["all", "light", "opening", "climate", "media", "sensor", "other"].map(
          (t) => html`<button class="chip ${this._type === t ? "on" : ""}" @click=${() => (this._type = t)}>
            ${this._t(`f_${t}`)}</button>`,
        )}
      </div>
      <input class="search" type="search" placeholder=${this._t("search")} .value=${this._search}
        @input=${(e) => (this._search = e.target.value)} />
      <ul>
        ${list.length
          ? list.map(
              (eid) => html`<li
                class="${pins[eid] ? "placed" : ""} ${this._armed === eid ? "armed" : ""}"
                data-eid=${eid}
                @pointerdown=${this._listDown}
                @pointermove=${this._listMove}
                @pointerup=${this._listUp}
                @pointercancel=${this._listUp}
              >
                <ha-state-icon .hass=${hass} .stateObj=${hass.states[eid]}></ha-state-icon>
                <span class="name">${entityName(hass, eid)}</span>
                ${pins[eid] ? html`<span class="tick" title=${this._t("placed")}>✓</span>` : nothing}
              </li>`,
            )
          : html`<li class="muted">${this._t("no_entities")}</li>`}
      </ul>
    </div>`;
  }

  // -------------------------------------------------------------------------------------------- placing pins
  /** Where an entity lands at plan point p: on the nearest wall for windows and doors, else where dropped. */
  _placeAt(eid, p) {
    if (isOpening(this.hass, eid)) {
      const snap = snapToWall(this._draft, p);
      if (snap) return snap;
    }
    return { x: r2(Math.round(p.x / 0.05) * 0.05), y: r2(Math.round(p.y / 0.05) * 0.05) };
  }

  _setPin(eid, pos) {
    const pin = { x: pos.x, y: pos.y };
    if (pos.wall) Object.assign(pin, { wall: pos.wall, offset: pos.offset, angle: pos.angle });
    this._draft.pins[eid] = pin;
    this._pinSel = eid;
    this._changed();
  }

  _unpin() {
    if (!this._pinSel) return;
    delete this._draft.pins[this._pinSel];
    this._pinSel = null;
    this._changed();
  }

  /** Plan point under a screen position, or null when it is not over the plan. */
  _planPointAt(clientX, clientY) {
    const el = this.renderRoot.querySelector(".plan-wrap");
    if (!el) return null;
    const b = el.getBoundingClientRect();
    if (clientX < b.left || clientX > b.right || clientY < b.top || clientY > b.bottom) return null;
    return this._point({ clientX, clientY });
  }

  _listDown(ev) {
    const eid = ev.currentTarget.dataset.eid;
    this._listDrag = { eid, x0: ev.clientX, y0: ev.clientY, moved: false };
    ev.currentTarget.setPointerCapture && ev.currentTarget.setPointerCapture(ev.pointerId);
    ev.preventDefault();
  }

  _listMove(ev) {
    const drag = this._listDrag;
    if (!drag) return;
    if (Math.hypot(ev.clientX - drag.x0, ev.clientY - drag.y0) > 6) drag.moved = true;
    if (!drag.moved) return;
    const p = this._planPointAt(ev.clientX, ev.clientY);
    this._ghost = p ? { eid: drag.eid, ...this._placeAt(drag.eid, p) } : null;
  }

  _listUp(ev) {
    const drag = this._listDrag;
    this._listDrag = null;
    this._ghost = null;
    if (!drag) return;
    if (!drag.moved) {
      this._armed = this._armed === drag.eid ? null : drag.eid; // tap: place with the next tap on the plan
      return;
    }
    const p = this._planPointAt(ev.clientX, ev.clientY);
    if (p) this._setPin(drag.eid, this._placeAt(drag.eid, p));
  }

  // -------------------------------------------------------------------------------------------- editor state
  _startEdit() {
    this._openFloor(this._floorId);
    this._edit = true;
  }

  _openFloor(fid) {
    this._floorId = fid;
    this._draft = clone(this._map.floors[fid] || emptyFloor());
    for (const k of Object.keys(emptyFloor())) if (this._draft[k] === undefined) this._draft[k] = emptyFloor()[k];
    this._sel = null;
    this._pinSel = null;
    this._armed = null;
    this._dirty = false;
    this._msg = null;
    this._history = null;
    const here = this._meta.areas.find((a) => a.floor_id === fid) || this._meta.areas[0];
    this._areaId = here ? here.area_id : null;
    this._listArea = this._areaId;
    this._loadBg(this._draft.background.url);
  }

  _pickFloor(e) {
    const fid = e.target.value;
    if (this._dirty && !confirm(this._t("confirm_discard"))) {
      e.target.value = this._floorId;
      return;
    }
    this._openFloor(fid);
  }

  _setTool(t) {
    if (t === "place") {
      // the devices of the room just worked on: the selected one, else the area chosen for drawing
      const s = this._sel;
      const area = s && s.group === "area" && this._draft.areas[s.gi] ? this._draft.areas[s.gi].area_id : this._areaId;
      if (area) this._listArea = area;
      this._allAreas = false;
    }
    this._tool = t;
    this._measure = null;
    this._realLength = "";
    this._sel = null;
    this._pinSel = null;
    this._armed = null;
    this._preview = null;
  }

  _gap() {
    const g = this._draft && this._draft.room_gap;
    return Number.isFinite(g) ? g : DEFAULT_GAP;
  }

  _setGap(value) {
    const v = Number(value);
    if (!Number.isFinite(v) || v < 0 || v > 1) return;
    this._draft.room_gap = r2(v);
    this._changed();
  }

  _evenGaps() {
    const gap = this._gap();
    const n = evenGaps(this._draft, gap);
    this._changed();
    this._msg = { text: this._t("evened", { n, gap }) };
  }

  /** The area a rectangle belongs to (null for the away zone – it may lie anywhere). */
  _ownerOf(sel) {
    return sel && sel.group === "area" && this._draft.areas[sel.gi] ? this._draft.areas[sel.gi].area_id : null;
  }

  /** An edge value: the nearest neighbour edge if one is close, else the grid. */
  _snapEdge(v, axis, side, lo, hi, areaId) {
    if (areaId) {
      const t = nearest(v, edgeTargets(this._draft, areaId, axis, side, lo, hi, this._gap()));
      if (t !== null) return r2(t);
    }
    return this._snap(v);
  }

  _pickArea(e) {
    this._areaId = e.target.value;
    this._sel = null; // a new area starts with a new rectangle, also at a corner of the previous one
  }

  _measureLength() {
    const m = this._measure;
    return m ? Math.hypot(m.b.x - m.a.x, m.b.y - m.a.y) : 0;
  }

  /** A measured point snaps to a corner of the wall or of a room nearby, else stays where it is. */
  /** Right angles snap: a wall corner lines up with its neighbouring corners (horizontal / vertical walls). */
  _squareVertex(q, neighbours) {
    const out = [q[0], q[1]];
    for (const axis of [0, 1]) {
      let best = null;
      for (const n of neighbours) {
        if (!n) continue;
        const d = Math.abs(n[axis] - q[axis]);
        const len = Math.abs(n[1 - axis] - q[1 - axis]);
        // close enough, or the wall is almost straight (under 5°) – long walls drawn a bit off still snap
        if ((d <= SNAP_M || d <= len * Math.tan((5 * Math.PI) / 180)) && (!best || d < best.d)) best = { d, v: n[axis] };
      }
      if (best) out[axis] = best.v;
    }
    return out;
  }

  _snapCorner(p) {
    const d = this._draft;
    const corners = [...d.outline.map(([x, y]) => ({ x, y }))];
    for (const { r } of rectsOf(d))
      corners.push({ x: r.x, y: r.y }, { x: r.x + r.w, y: r.y }, { x: r.x, y: r.y + r.h }, { x: r.x + r.w, y: r.y + r.h });
    let best = null;
    let dist = Math.max(0.3, this._grid);
    for (const c of corners) {
      const dd = Math.hypot(c.x - p.x, c.y - p.y);
      if (dd < dist) [best, dist] = [c, dd];
    }
    return best ? { ...best } : { x: r2(p.x), y: r2(p.y) };
  }

  _applyScale() {
    const len = this._measureLength();
    const real = Number(this._realLength);
    if (!(len > 0.05) || !(real > 0)) return;
    const f = real / len;
    this._draft = scaleFloor(clone(this._draft), f);
    this._measure = null;
    this._realLength = "";
    this._changed();
    this._msg = { text: this._t("scaled", { f: f.toFixed(3) }) };
  }

  _changed() {
    this._dirty = true;
    this._msg = null;
    this._draft = { ...this._draft };
  }

  /** Uploaded images need the login: fetched with the token and shown from a local blob URL. */
  async _loadBg(url) {
    url = url || null;
    this._bgUrl = url;
    this._bgSize = null;
    if (this._bgHref && this._bgHref.startsWith("blob:")) URL.revokeObjectURL(this._bgHref);
    this._bgHref = null;
    if (!url) return;
    let href = url;
    if (url.startsWith("/api/")) {
      try {
        const res = await this.hass.fetchWithAuth(url);
        if (!res.ok) throw new Error(String(res.status));
        href = URL.createObjectURL(await res.blob());
      } catch (_err) {
        if (this._bgUrl === url) this._msg = { text: this._t("bg_failed"), error: true };
        return;
      }
      if (this._bgUrl !== url) {
        URL.revokeObjectURL(href);
        return;
      }
    }
    const img = new Image();
    img.onload = () => {
      if (this._bgUrl !== url) return;
      this._bgHref = href;
      this._bgSize = { w: img.naturalWidth || 1000, h: img.naturalHeight || 1000 };
    };
    img.onerror = () => {
      if (this._bgUrl === url) this._msg = { text: this._t("bg_failed"), error: true };
    };
    img.src = href;
  }

  async _upload(blob, filename) {
    const form = new FormData();
    form.append("file", blob, filename);
    const res = await this.hass.fetchWithAuth(UPLOAD_URL, { method: "POST", body: form });
    const body = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(body.message || `HTTP ${res.status}`);
    return body.url;
  }

  async _uploadBg(ev) {
    const file = ev.target.files && ev.target.files[0];
    ev.target.value = "";
    if (!file) return;
    this._busy = true;
    this._msg = { text: this._t("uploading") };
    try {
      const url = await this._upload(file, file.name);
      this._draft.background.url = url;
      this._loadBg(url);
      this._changed();
    } catch (err) {
      this._msg = { text: (err && err.message) || String(err), error: true };
    } finally {
      this._busy = false;
    }
  }

  async _importFile(ev) {
    const file = ev.target.files && ev.target.files[0];
    ev.target.value = "";
    if (!file) return;
    const text = await file.text();
    let plan = null;
    try {
      plan = parsePlanSvg(text);
    } catch (_err) {
      plan = null;
    }
    if (!plan || plan.empty || (!plan.rooms.length && !plan.outline.length)) {
      this._import = null;
      this._msg = { text: this._t("import_none"), error: true };
      return;
    }
    const here = this._meta.areas.filter((a) => a.floor_id === this._floorId);
    const rest = this._meta.areas.filter((a) => a.floor_id !== this._floorId);
    const match = (name) => {
      const n = norm(name);
      if (!n) return "";
      const hit = [...here, ...rest].find((a) => norm(a.name) === n || norm(a.area_id) === n);
      return hit ? hit.area_id : "";
    };
    this._import = {
      plan,
      text,
      assign: plan.rooms.map((r) => match(r.name)),
      outline: plan.outline.length >= 3,
      background: true,
    };
    this._msg = null;
  }

  async _applyImport() {
    const imp = this._import;
    if (!imp) return;
    const d = clone(this._draft);
    const { plan } = imp;
    const areas = new Map();
    plan.rooms.forEach((room, i) => {
      const id = imp.assign[i];
      if (!id) return;
      const a = areas.get(id) || { area_id: id, outdoor: room.outdoor, rects: [] };
      a.rects.push(...room.rects);
      a.outdoor = a.outdoor || room.outdoor;
      areas.set(id, a);
    });
    d.areas = [...d.areas.filter((a) => !areas.has(a.area_id)), ...areas.values()];
    if (imp.outline) d.outline = plan.outline;
    if (plan.away.length) d.virtual_zones = [{ type: "away", rects: plan.away }];
    for (const pin of Object.values(d.pins)) {
      // wall positions of replaced walls and rooms no longer fit: keep the pins where they are
      const m = pin.wall && pin.wall.match(/^area:(.+):\d+:[nesw]$/);
      if (pin.wall && ((imp.outline && pin.wall.startsWith("outline:")) || (m && areas.has(m[1])))) {
        delete pin.wall;
        delete pin.offset;
      }
    }
    this._busy = true;
    try {
      if (imp.background) {
        const b = plan.background;
        const sized = sizedSvg(imp.text, b.w, b.h);
        const url = await this._upload(new Blob([sized], { type: "image/svg+xml" }), "plan.svg");
        d.background = { url, x: b.x, y: b.y, scale: b.scale, opacity: d.background.opacity || 0.4, rotation: 0 };
      }
      this._draft = d;
      this._sel = null;
      this._import = null;
      this._loadBg(d.background.url);
      this._changed();
      this._msg = { text: this._t("imported", { rooms: areas.size }) };
    } catch (err) {
      this._msg = { text: (err && err.message) || String(err), error: true };
    } finally {
      this._busy = false;
    }
  }

  _renderImport() {
    const imp = this._import;
    const areaOpts = (sel) => html`
      <option value="" ?selected=${!sel}>${this._t("skip")}</option>
      ${this._meta.areas.map((a) => html`<option value=${a.area_id} ?selected=${a.area_id === sel}>${a.name}</option>`)}
    `;
    return html`<details class="panel" ?open=${!!imp}>
      <summary>${this._t("import_svg")}</summary>
      <div class="hint">${this._t("import_hint")}</div>
      <div class="toolbar">
        <label class="filebtn">${this._t("import_choose")}
          <input type="file" accept=".svg,image/svg+xml" @change=${this._importFile} />
        </label>
        <a href=${EXAMPLE_URL} download="homepresence-floorplan-example.svg" target="_blank">${this._t("example")}</a>
      </div>
      ${imp
        ? html`<div class="hint">
              ${this._t("import_found", {
                rooms: imp.plan.rooms.length,
                matched: imp.assign.filter(Boolean).length,
                scale: imp.plan.scaleFrom,
              })}
            </div>
            <table class="import">
              <tr><th>${this._t("import_room")}</th><th>${this._t("area")}</th></tr>
              ${imp.plan.rooms.map(
                (r, i) => html`<tr>
                  <td>${r.name || "?"}${r.outdoor ? html` <span class="tag">${this._t("outdoor")}</span>` : nothing}</td>
                  <td>
                    <select @change=${(e) => {
                      imp.assign[i] = e.target.value;
                      this._import = { ...imp };
                    }}>${areaOpts(imp.assign[i])}</select>
                  </td>
                </tr>`,
              )}
            </table>
            ${imp.plan.warnings.length
              ? html`<div class="hint">${imp.plan.warnings.map((w) => w.replace("approx", this._t("approx"))).join(" · ")}</div>`
              : nothing}
            <div class="toolbar">
              ${imp.plan.outline.length >= 3
                ? html`<label class="check"><input type="checkbox" .checked=${imp.outline}
                    @change=${(e) => (this._import = { ...imp, outline: e.target.checked })} />${this._t("import_outline")}</label>`
                : nothing}
              <label class="check"><input type="checkbox" .checked=${imp.background}
                @change=${(e) => (this._import = { ...imp, background: e.target.checked })} />${this._t("import_bg")}</label>
              <button class="primary small" ?disabled=${this._busy} @click=${this._applyImport}>${this._t("import_apply")}</button>
              <button class="small" @click=${() => (this._import = null)}>${this._t("cancel")}</button>
            </div>`
        : nothing}
    </details>`;
  }

  /** Turn the background a quarter clockwise around its middle. */
  _rotateBg() {
    const bg = this._draft.background;
    if (this._bgSize) {
      const { box } = bgPlace(bg, this._bgSize);
      bg.x = r2(bg.x + (box.w - box.h) / 2);
      bg.y = r2(bg.y + (box.h - box.w) / 2);
    }
    bg.rotation = ((bg.rotation || 0) + 90) % 360;
    this._changed();
  }

  _setBg(key, value) {
    const bg = this._draft.background;
    if (key === "url") {
      bg.url = value.trim() || null;
      this._loadBg(bg.url);
    } else {
      const v = Number(value);
      if (!Number.isFinite(v)) return;
      bg[key] = key === "opacity" ? Math.min(1, Math.max(0, v)) : key === "scale" ? Math.max(0.001, v) : r2(v);
    }
    this._changed();
  }

  _selRect() {
    const s = this._sel;
    if (!s || !this._draft) return null;
    const list = s.group === "area" ? this._draft.areas : this._draft.virtual_zones;
    const g = list[s.gi];
    return g ? g.rects[s.ri] || null : null;
  }

  _setRect(key, value) {
    const r = this._selRect();
    const v = Number(value);
    if (!r || !Number.isFinite(v)) return;
    const prev = { ...r };
    r[key] = key === "w" || key === "h" ? Math.max(this._grid, r2(v)) : r2(v);
    const id = this._ownerOf(this._sel);
    if (id && overlapsOther(this._draft, id, r, this._gap()) && !overlapsOther(this._draft, id, prev, this._gap())) {
      Object.assign(r, prev);
      this._msg = { text: this._t("no_overlap"), error: true };
      this._draft = { ...this._draft };
      return;
    }
    this._changed();
  }

  _setOutdoor(on) {
    const a = this._sel && this._sel.group === "area" ? this._draft.areas[this._sel.gi] : null;
    if (!a) return;
    a.outdoor = on;
    this._changed();
  }

  _removeSel() {
    const s = this._sel;
    if (!s) return;
    const list = s.group === "area" ? this._draft.areas : this._draft.virtual_zones;
    list[s.gi].rects.splice(s.ri, 1);
    if (!list[s.gi].rects.length) list.splice(s.gi, 1);
    this._sel = null;
    this._changed();
  }

  _undoPoint() {
    this._draft.outline.pop();
    this._changed();
  }

  _clearOutline() {
    this._draft.outline = [];
    this._changed();
  }

  // -------------------------------------------------------------------------------------------- pointer
  _point(ev) {
    const el = this.renderRoot.querySelector(".plan-wrap svg.plan");
    const m = el.getScreenCTM();
    if (!m) return { x: 0, y: 0 };
    const p = new DOMPoint(ev.clientX, ev.clientY).matrixTransform(m.inverse());
    return { x: p.x, y: p.y };
  }

  _snap(v) {
    return r2(Math.round(v / this._grid) * this._grid);
  }

  _down(ev) {
    if (ev.button !== undefined && ev.button !== 0) return;
    const hit = ev.target.closest ? ev.target.closest("[data-kind]") : null;
    const ds = (hit && hit.dataset) || {};
    const p = this._point(ev);
    const d = this._draft;
    const capture = () => ev.currentTarget.setPointerCapture && ev.currentTarget.setPointerCapture(ev.pointerId);
    if (this._armed) {
      this._setPin(this._armed, this._placeAt(this._armed, p));
      this._armed = null;
      ev.preventDefault();
      return;
    }
    if (ds.kind === "pin" && (this._tool === "select" || this._tool === "place")) {
      this._pinSel = ds.eid;
      this._sel = null;
      this._drag = { mode: "pin", eid: ds.eid };
      capture();
      ev.preventDefault();
      return;
    }
    if (this._tool === "place") {
      this._pinSel = null;
      return;
    }
    if (this._tool === "select") {
      this._pinSel = null;
      if (ds.kind === "handle") {
        this._drag = { mode: "resize", corner: ds.corner, orig: { ...this._selRect() } };
      } else if (ds.kind === "vertex") {
        this._drag = { mode: "vertex", vi: Number(ds.vi) };
      } else if (ds.kind === "rect") {
        this._sel = { group: ds.group, gi: Number(ds.gi), ri: Number(ds.ri) };
        this._drag = { mode: "move", p0: p, orig: { ...this._selRect() } };
      } else {
        this._sel = null;
        return;
      }
      capture();
      ev.preventDefault();
      return;
    }
    if (this._tool === "outline") {
      const first = d.outline[0];
      const q = this._squareVertex([this._snap(p.x), this._snap(p.y)], [
        d.outline[d.outline.length - 1],
        d.outline.length >= 2 ? first : null,
      ]);
      if (first && d.outline.length >= 3 && Math.hypot(first[0] - q[0], first[1] - q[1]) < this._grid * 0.75) {
        this._setTool("select"); // closed
        return;
      }
      const last = d.outline[d.outline.length - 1];
      if (!last || last[0] !== q[0] || last[1] !== q[1]) {
        d.outline.push(q);
        this._changed();
      }
      ev.preventDefault();
      return;
    }
    if (this._tool === "scale") {
      const a = this._snapCorner(p);
      this._measure = { a, b: a };
      this._drag = { mode: "measure" };
      capture();
      ev.preventDefault();
      return;
    }
    if (this._tool === "rect" || this._tool === "away") {
      // the selected rectangle can be adjusted right away: its corners resize it, dragging it moves it
      const s = this._sel;
      const own = s && (this._tool === "away" ? s.group === "zone" : s.group === "area" && this._draft.areas[s.gi].area_id === this._areaId);
      if (ds.kind === "handle" && own) {
        this._drag = { mode: "resize", corner: ds.corner, orig: { ...this._selRect() } };
        capture();
        ev.preventDefault();
        return;
      }
      if (ds.kind === "rect" && own && s.group === ds.group && s.gi === Number(ds.gi) && s.ri === Number(ds.ri)) {
        this._drag = { mode: "move", p0: p, orig: { ...this._selRect() } };
        capture();
        ev.preventDefault();
        return;
      }
      if (this._tool === "rect" && !this._areaId) return;
      const areaId = this._tool === "rect" ? this._areaId : null;
      if (areaId && overlapsOther(this._draft, areaId, { x: p.x - 0.001, y: p.y - 0.001, w: 0.002, h: 0.002 })) {
        this._msg = { text: this._t("no_overlap"), error: true };
        return;
      }
      const p0 = {
        x: this._snapEdge(p.x, "x", "start", p.y, p.y, areaId),
        y: this._snapEdge(p.y, "y", "start", p.x, p.x, areaId),
      };
      this._drag = { mode: "new", p0, areaId };
      this._preview = { ...this._drag.p0, w: 0, h: 0 };
      capture();
      ev.preventDefault();
    }
  }

  _move(ev) {
    const drag = this._drag;
    if (!drag) return;
    const p = this._point(ev);
    const s = (v) => this._snap(v);
    const g = this._grid;
    if (drag.mode === "new") {
      const id = drag.areaId;
      const right = p.x >= drag.p0.x;
      const down = p.y >= drag.p0.y;
      const [ylo, yhi] = [Math.min(drag.p0.y, p.y), Math.max(drag.p0.y, p.y)];
      const [xlo, xhi] = [Math.min(drag.p0.x, p.x), Math.max(drag.p0.x, p.x)];
      const x = this._snapEdge(p.x, "x", right ? "end" : "start", ylo, yhi, id);
      const y = this._snapEdge(p.y, "y", down ? "end" : "start", xlo, xhi, id);
      const next = {
        x: Math.min(drag.p0.x, x),
        y: Math.min(drag.p0.y, y),
        w: r2(Math.abs(x - drag.p0.x)),
        h: r2(Math.abs(y - drag.p0.y)),
      };
      if (!id || !overlapsOther(this._draft, id, next, this._gap())) this._preview = next; // else it stays at the neighbour
      return;
    }
    if (drag.mode === "measure") {
      this._measure = { a: this._measure.a, b: this._snapCorner(p) };
      return;
    }
    if (drag.mode === "vertex") {
      const o = this._draft.outline;
      const n = o.length;
      const neighbours = n >= 3 ? [o[(drag.vi - 1 + n) % n], o[(drag.vi + 1) % n]] : o.filter((_, i) => i !== drag.vi);
      o[drag.vi] = this._squareVertex([s(p.x), s(p.y)], neighbours);
      this._changed();
      return;
    }
    if (drag.mode === "pin") {
      const pos = this._placeAt(drag.eid, p);
      this._setPin(drag.eid, pos);
      return;
    }
    const r = this._selRect();
    if (!r) return;
    const o = drag.orig;
    const id = this._ownerOf(this._sel);
    const prev = { ...r };
    if (drag.mode === "move") {
      // the rectangle moves on the grid unless one of its edges is close to a neighbour's
      let x = s(o.x + p.x - drag.p0.x);
      let y = s(o.y + p.y - drag.p0.y);
      if (id) {
        const rx = o.x + p.x - drag.p0.x;
        const ry = o.y + p.y - drag.p0.y;
        const tx = [
          [nearest(rx, edgeTargets(this._draft, id, "x", "start", ry, ry + o.h, this._gap())), 0],
          [nearest(rx + o.w, edgeTargets(this._draft, id, "x", "end", ry, ry + o.h, this._gap())), o.w],
        ].filter(([t]) => t !== null);
        const ty = [
          [nearest(ry, edgeTargets(this._draft, id, "y", "start", rx, rx + o.w, this._gap())), 0],
          [nearest(ry + o.h, edgeTargets(this._draft, id, "y", "end", rx, rx + o.w, this._gap())), o.h],
        ].filter(([t]) => t !== null);
        const best = (list, raw) =>
          list.reduce((b, [t, off]) => (b === null || Math.abs(t - off - raw) < Math.abs(b - raw) ? t - off : b), null);
        const bx = best(tx, rx);
        const by = best(ty, ry);
        if (bx !== null) x = r2(bx);
        if (by !== null) y = r2(by);
      }
      r.x = x;
      r.y = y;
    } else if (drag.mode === "resize") {
      let x1 = o.x;
      let y1 = o.y;
      let x2 = o.x + o.w;
      let y2 = o.y + o.h;
      if (drag.corner.includes("w")) x1 = Math.min(this._snapEdge(p.x, "x", "start", y1, y2, id), x2 - g);
      else x2 = Math.max(this._snapEdge(p.x, "x", "end", y1, y2, id), x1 + g);
      if (drag.corner.includes("n")) y1 = Math.min(this._snapEdge(p.y, "y", "start", x1, x2, id), y2 - g);
      else y2 = Math.max(this._snapEdge(p.y, "y", "end", x1, x2, id), y1 + g);
      Object.assign(r, { x: r2(x1), y: r2(y1), w: r2(x2 - x1), h: r2(y2 - y1) });
    }
    // stops at the neighbour (a plan that overlapped already, e.g. an older one, can still be pulled apart)
    const gap = this._gap();
    if (id && overlapsOther(this._draft, id, r, gap) && !overlapsOther(this._draft, id, prev, gap)) Object.assign(r, prev);
    this._changed();
  }

  _up(ev) {
    const drag = this._drag;
    this._drag = null;
    if (ev.currentTarget.releasePointerCapture && ev.pointerId !== undefined) {
      try {
        ev.currentTarget.releasePointerCapture(ev.pointerId);
      } catch (_e) {
        /* not captured */
      }
    }
    if (drag && drag.mode === "measure") {
      if (this._measureLength() < 0.05) this._measure = null;
      else this._measure = { ...this._measure }; // re-render: the length input appears once the line is done
      if (this._measure) this.updateComplete.then(() => this.renderRoot.querySelector("input.len")?.focus());
      return;
    }
    if (!drag || drag.mode !== "new") return;
    const p = this._preview;
    this._preview = null;
    if (!p || p.w < this._grid || p.h < this._grid) return;
    const rect = { x: p.x, y: p.y, w: p.w, h: p.h };
    const d = this._draft;
    if (this._tool === "rect") {
      let gi = d.areas.findIndex((a) => a.area_id === this._areaId);
      if (gi < 0) {
        d.areas.push({ area_id: this._areaId, outdoor: false, rects: [] });
        gi = d.areas.length - 1;
      }
      d.areas[gi].rects.push(rect);
      // stay in the area tool: the new rectangle is selected and can be adjusted; devices come later
      this._sel = { group: "area", gi, ri: d.areas[gi].rects.length - 1 };
    } else {
      let gi = d.virtual_zones.findIndex((z) => z.type === "away");
      if (gi < 0) {
        d.virtual_zones.push({ type: "away", rects: [] });
        gi = d.virtual_zones.length - 1;
      }
      d.virtual_zones[gi].rects.push(rect);
      this._sel = { group: "zone", gi, ri: d.virtual_zones[gi].rects.length - 1 };
    }
    this._changed();
  }

  _key(ev) {
    if ((ev.key === "Delete" || ev.key === "Backspace") && (this._sel || this._pinSel)) {
      if (this._pinSel) this._unpin();
      else this._removeSel();
      ev.preventDefault();
    } else if (ev.key === "Escape") {
      this._armed = null;
      this._pinSel = null;
      this._sel = null;
      this._preview = null;
      this._drag = null;
    }
  }

  // -------------------------------------------------------------------------------------------- save
  async _save() {
    const floor = pruneRects(clone(this._draft));
    for (const [eid, pin] of Object.entries(floor.pins)) {
      if (!pin.wall) continue;
      const e = walls(floor).find((w) => w.ref === pin.wall);
      if (!e) {
        delete pin.wall; // the wall is gone: keep the last position
        delete pin.offset;
        continue;
      }
      const len = Math.hypot(e.b[0] - e.a[0], e.b[1] - e.a[1]);
      pin.offset = r2(Math.min(pin.offset || 0, len));
      Object.assign(pin, onWall(e, pin.offset));
      floor.pins[eid] = pin;
    }
    try {
      const res = await this.hass.callWS({ type: `${WS}/save_floor`, floor_id: this._floorId, floor });
      this._map = { ...this._map, floors: { ...this._map.floors, [res.floor_id]: res.floor } };
      this._revs = { ...this._revs, [res.floor_id]: res.rev };
      this._draft = clone(res.floor);
      this._dirty = false;
      this._history = null;
      this._msg = { text: this._t("saved", { rev: res.rev }) };
    } catch (err) {
      this._msg = { text: (err && err.message) || String(err), error: true };
    }
  }

  _cancel() {
    if (this._dirty && !confirm(this._t("confirm_discard"))) return;
    this._edit = false;
    this._draft = null;
    this._history = null;
    this._sel = null;
    this._dirty = false;
    this._msg = null;
    const floor = this._map.floors[this._floorId];
    this._loadBg(floor && floor.background && floor.background.url);
  }

  async _deleteFloor() {
    if (!confirm(this._t("confirm_delete"))) return;
    try {
      const res = await this.hass.callWS({ type: `${WS}/delete_floor`, floor_id: this._floorId });
      this._revs = { ...this._revs, [this._floorId]: res.rev };
      this._history = null;
      const floors = { ...this._map.floors };
      delete floors[this._floorId];
      this._map = { ...this._map, floors };
      this._openFloor(this._floorId);
    } catch (err) {
      this._msg = { text: (err && err.message) || String(err), error: true };
    }
  }

  static styles = css`
    :host {
      display: block;
    }
    ha-card {
      padding: 12px;
      overflow: hidden;
      position: relative;
      container-type: inline-size;
    }
    .head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 4px;
      margin-bottom: 8px;
      min-height: 36px;
    }
    .icon-btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      min-width: 36px;
      min-height: 36px;
      padding: 0 10px;
      border-radius: 18px;
      border: none;
      background: transparent;
      color: var(--primary-text-color, #222);
      font-size: 0.9em;
      --mdc-icon-size: 20px;
    }
    .icon-btn:hover {
      background: rgba(127, 127, 127, 0.12);
    }
    .icon-btn.on {
      color: var(--primary-color, #03a9f4);
      background: rgba(var(--rgb-primary-color, 3, 169, 244), 0.12);
    }
    @container (max-width: 520px) {
      .icon-btn .label {
        display: none;
      }
      .icon-btn {
        padding: 0;
        justify-content: center;
      }
    }
    button:focus-visible,
    select:focus-visible,
    .pin.item:focus-visible,
    .avatar:focus-visible {
      outline: 2px solid var(--primary-color, #03a9f4);
      outline-offset: 2px;
    }
    .state-msg {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      padding: 32px 16px;
      text-align: center;
      color: var(--secondary-text-color, #666);
      --mdc-icon-size: 40px;
    }
    .state-msg .error {
      color: var(--error-color, #db4437);
    }
    .spinner {
      width: 28px;
      height: 28px;
      border-radius: 50%;
      border: 3px solid rgba(127, 127, 127, 0.25);
      border-top-color: var(--primary-color, #03a9f4);
      animation: hp-spin 0.9s linear infinite;
    }
    @keyframes hp-spin {
      to {
        transform: rotate(360deg);
      }
    }
    ha-card:has(> .overlay) {
      min-height: 340px; /* room for the sheet on a small card */
    }
    .overlay {
      position: absolute;
      inset: 0;
      z-index: 5;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 12px;
      background: rgba(0, 0, 0, 0.32);
      animation: hp-fade 0.15s ease-out;
    }
    .sheet {
      width: min(440px, 100%);
      max-height: 100%;
      overflow: auto;
      outline: none;
      border-radius: 12px;
      box-shadow: 0 8px 28px rgba(0, 0, 0, 0.3);
    }
    .sheet .popup {
      margin: 0;
      padding: 16px;
      gap: 8px;
      background: var(--card-background-color, #fff);
      border: none;
      border-radius: 12px;
    }
    @keyframes hp-fade {
      from {
        opacity: 0;
      }
    }
    .person-panel .popup-head {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .person-panel .face {
      width: 40px;
      height: 40px;
      flex: none;
      border-radius: 50%;
      object-fit: cover;
      display: flex;
      align-items: center;
      justify-content: center;
      background: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
      font-weight: 600;
    }
    .person-panel .where {
      color: var(--secondary-text-color, #666);
      font-size: 0.9em;
    }
    .meter {
      height: 6px;
      border-radius: 3px;
      background: rgba(127, 127, 127, 0.2);
      overflow: hidden;
    }
    .meter i {
      display: block;
      height: 100%;
      background: var(--primary-color, #03a9f4);
    }
    .pin.item.pending {
      animation: hp-busy 0.8s ease-in-out infinite alternate;
    }
    @keyframes hp-busy {
      to {
        opacity: 0.4;
      }
    }
    .pin.item::after,
    .avatar::after {
      content: "";
      position: absolute;
      inset: -6px;
      border-radius: 50%;
    }
    @media (prefers-reduced-motion: reduce) {
      .pin,
      .avatar,
      .overlay,
      .view .room-fill rect,
      .view .zone {
        transition: none !important;
        animation: none !important;
      }
    }
    .title {
      font-size: 1.15em;
      font-weight: 500;
    }
    select.title {
      font: inherit;
      font-size: 1.15em;
      font-weight: 500;
      color: inherit;
      background: transparent;
      border: none;
      padding: 2px 0;
      cursor: pointer;
    }
    .plan-wrap {
      position: relative;
      margin: 0 auto;
      user-select: none;
      outline: none;
    }
    .plan-wrap.editing {
      touch-action: none;
      background: var(--secondary-background-color, #f5f5f5);
      border-radius: 6px;
    }
    svg.plan {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      display: block;
    }
    .pins {
      position: absolute;
      inset: 0;
      pointer-events: none;
    }
    .pin {
      position: absolute;
      display: flex;
      align-items: center;
      justify-content: center;
      width: 26px;
      height: 26px;
      border-radius: 50%;
      background: var(--card-background-color, #fff);
      box-shadow: 0 0 0 1px var(--divider-color, #ccc);
      color: var(--state-icon-color, #44739e);
      --mdc-icon-size: 18px;
    }
    .pin.edit {
      pointer-events: auto;
      cursor: grab;
    }
    .pin.sel {
      box-shadow: 0 0 0 2px var(--accent-color, #ff9800);
    }
    .pin.ghost {
      opacity: 0.6;
      box-shadow: 0 0 0 2px dashed var(--accent-color, #ff9800);
    }
    .pin.item,
    .pin.device,
    .pin.scanner,
    .avatar {
      width: var(--s, 26px);
      height: var(--s, 26px);
      --mdc-icon-size: calc(var(--s, 26px) * 0.66);
      transform: translate(-50%, -50%);
      transition:
        left 0.8s ease,
        top 0.8s ease,
        opacity 0.3s;
    }
    .pin.item {
      pointer-events: auto;
      cursor: pointer;
      touch-action: manipulation;
    }
    .pin.item.on {
      color: var(--c);
      box-shadow:
        0 0 0 1px var(--c),
        0 0 6px var(--c);
    }
    .pin.item.unavail {
      opacity: 0.5;
    }
    .pin.scanner {
      color: var(--secondary-text-color, #888);
      opacity: 0.8;
    }
    .pin .ring {
      position: absolute;
      inset: -4px;
      border-radius: 50%;
      background: var(--ring);
      -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 3px), #000 calc(100% - 3px));
      mask: radial-gradient(farthest-side, transparent calc(100% - 3px), #000 calc(100% - 3px));
    }
    .pin.alarm.idle .ring {
      -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 1.5px), #000 calc(100% - 1.5px));
      mask: radial-gradient(farthest-side, transparent calc(100% - 1.5px), #000 calc(100% - 1.5px));
      opacity: 0.55;
    }
    .pin.alarm.bypassed .ring {
      background: none;
      border: 2px dashed var(--secondary-text-color, #888);
      -webkit-mask: none;
      mask: none;
      box-sizing: border-box;
    }
    .pin.alarm.alert {
      color: var(--error-color, #db4437);
      animation: hp-pulse 1s ease-in-out infinite;
    }
    .pin.alarm.alert .ring {
      background: var(--error-color, #db4437);
    }
    @keyframes hp-pulse {
      50% {
        box-shadow: 0 0 0 6px rgba(219, 68, 55, 0.35);
      }
    }
    .pin.device {
      color: var(--primary-color, #03a9f4);
      z-index: 1;
    }
    .pin.device.away {
      color: var(--secondary-text-color, #888);
    }
    .pin.device.unknown {
      opacity: 0.45;
      filter: grayscale(1);
    }
    .avatar {
      position: absolute;
      z-index: 2;
      display: flex;
      align-items: center;
      justify-content: center;
      border-radius: 50%;
      background: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
      font-size: calc(var(--s) * 0.38);
      font-weight: 600;
      box-shadow:
        0 0 0 2px var(--card-background-color, #fff),
        0 1px 4px rgba(0, 0, 0, 0.3);
      pointer-events: auto;
      cursor: pointer;
    }
    .avatar img {
      width: 100%;
      height: 100%;
      border-radius: 50%;
      object-fit: cover;
    }
    .avatar.away {
      filter: grayscale(0.6);
      opacity: 0.85;
    }
    .avatar.state-unknown {
      filter: grayscale(1);
      opacity: 0.5;
    }
    .avatar.edge {
      box-shadow:
        0 0 0 2px var(--warning-color, #ff9800),
        0 1px 4px rgba(0, 0, 0, 0.3);
    }
    .avatar.guests {
      background: var(--accent-color, #ff9800);
      pointer-events: none;
    }
    .under {
      position: absolute;
      top: 100%;
      left: 50%;
      transform: translateX(-50%);
      margin-top: 2px;
      font-size: 10px;
      font-weight: 400;
      line-height: 1.1;
      white-space: nowrap;
      color: var(--secondary-text-color, #666);
      background: var(--card-background-color, #fff);
      border-radius: 4px;
      padding: 0 3px;
    }
    .device-line {
      stroke: var(--primary-color, #03a9f4);
      stroke-width: 0.03;
      stroke-dasharray: 0.08 0.06;
      opacity: 0.6;
      pointer-events: none;
    }
    .room.lit .room-fill {
      fill: var(--state-light-active-color, #ffc107);
      opacity: 0.3;
    }
    .room.occupied:not(.lit) .room-fill {
      opacity: 0.25;
    }
    .view .room-fill rect,
    .view .zone {
      transition:
        fill 0.4s,
        opacity 0.4s;
    }
    .chips {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin: 0 0 8px;
    }
    .chip {
      padding: 2px 10px;
      border-radius: 14px;
      font-size: 0.82em;
      color: var(--secondary-text-color, #666);
    }
    .chip.on {
      background: var(--primary-color, #03a9f4);
      border-color: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }
    .chips.layers .chip {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      min-height: 32px;
      padding: 0 12px 0 8px;
      border-radius: 16px;
      --mdc-icon-size: 16px;
    }
    .chips.layers .chip.on {
      background: rgba(var(--rgb-primary-color, 3, 169, 244), 0.15);
      border-color: transparent;
      color: var(--primary-color, #03a9f4);
    }
    .head .spacer {
      flex: 1;
    }
    .lights-off {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      --mdc-icon-size: 18px;
    }
    .popup {
      margin: 8px 0;
      padding: 10px 12px;
      border-radius: 8px;
      border: 1px solid var(--divider-color, #ccc);
      background: var(--secondary-background-color, #f5f5f5);
      font-size: 0.92em;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .popup-head {
      font-size: 1.05em;
    }
    ul.plain {
      margin: 0;
      padding-left: 18px;
    }
    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      font-size: 0.8em;
      color: var(--secondary-text-color, #666);
      margin-top: 6px;
    }
    .legend i {
      display: inline-block;
      width: 10px;
      height: 10px;
      border-radius: 50%;
      margin-right: 4px;
      vertical-align: -1px;
    }
    .alarm-tile {
      position: absolute;
      bottom: 4px;
      right: 4px;
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 3px 8px;
      font-size: 0.8em;
      --mdc-icon-size: 18px;
      border-radius: 14px;
      opacity: 0.92;
    }
    .alarm-tile[class*="state-armed"] {
      color: var(--error-color, #db4437);
      border-color: var(--error-color, #db4437);
    }
    .alarm-tile.state-triggered {
      background: var(--error-color, #db4437);
      color: #fff;
    }
    .calibrating {
      cursor: crosshair;
    }
    .room.uncovered .room-edge {
      stroke: var(--warning-color, #ff9800);
      stroke-dasharray: 0.2 0.12;
    }
    .sample {
      fill: var(--secondary-text-color, #888);
      fill-opacity: 0.6;
      stroke: var(--card-background-color, #fff);
      stroke-width: 0.04;
      cursor: pointer;
    }
    .sample.mine {
      fill: var(--primary-color, #03a9f4);
      fill-opacity: 0.9;
    }
    .sample.sel {
      stroke: var(--error-color, #db4437);
      stroke-width: 0.08;
    }
    .rec-spot {
      fill: var(--success-color, #4caf50);
      fill-opacity: 0.15;
    }
    .rec-ring {
      fill: none;
      stroke: var(--success-color, #4caf50);
      stroke-width: 0.08;
      transform-box: fill-box;
      transform-origin: center;
      transform: rotate(-90deg);
      transition: stroke-dasharray 0.9s linear;
    }
    .away-row {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-top: 6px;
    }
    .opening {
      stroke: var(--primary-text-color, #222);
      stroke-width: 0.18;
      stroke-linecap: butt;
    }
    .opening.open {
      stroke: var(--warning-color, #ff9800);
    }
    .work {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: flex-start;
    }
    .canvas {
      flex: 3 1 320px;
      min-width: 0;
    }
    .entities {
      flex: 1 1 220px;
      max-height: 60vh;
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 0.9em;
    }
    .entities ul {
      list-style: none;
      margin: 0;
      padding: 0;
      overflow-y: auto;
      border: 1px solid var(--divider-color, #ccc);
      border-radius: 6px;
    }
    .entities li {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 6px 8px;
      border-bottom: 1px solid var(--divider-color, #eee);
      cursor: grab;
      touch-action: none;
      --mdc-icon-size: 18px;
    }
    .entities li.placed .name {
      color: var(--secondary-text-color, #888);
    }
    .entities li.armed {
      background: var(--accent-color, #ff9800);
      color: var(--text-primary-color, #fff);
    }
    .entities .name {
      flex: 1;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .tick {
      color: var(--success-color, #4caf50);
    }
    .chips {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
    }
    button.chip {
      padding: 2px 8px;
      border-radius: 12px;
      font-size: 0.85em;
    }
    button.chip.on {
      background: var(--primary-color, #03a9f4);
      border-color: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }
    input.search {
      width: 100%;
      box-sizing: border-box;
    }
    .muted {
      color: var(--secondary-text-color, #888);
    }
    .grid {
      fill: none;
      stroke: var(--divider-color, #ccc);
      stroke-width: 0.01;
    }
    .grid-m {
      fill: none;
      stroke: var(--secondary-text-color, #999);
      stroke-width: 0.02;
      opacity: 0.5;
    }
    .outline {
      fill: var(--card-background-color, #fff);
      fill-opacity: 0.6;
      stroke: var(--primary-text-color, #222);
      stroke-width: 0.15;
      stroke-linejoin: round;
    }
    .outline-open {
      fill: none;
      stroke: var(--primary-color, #03a9f4);
      stroke-width: 0.1;
      stroke-dasharray: 0.3 0.2;
    }
    .room {
      color: var(--primary-color, #03a9f4);
    }
    .room.outdoor {
      color: var(--success-color, #4caf50);
    }
    .room-fill {
      fill: currentColor;
      opacity: 0.12;
    }
    .room-edge {
      fill: none;
      stroke: var(--primary-text-color, #222);
      stroke-opacity: 0.85;
      stroke-linecap: square;
      stroke-linejoin: miter;
      pointer-events: none;
    }
    .room.outdoor .room-edge {
      stroke: currentColor;
      stroke-opacity: 1;
    }
    .sel-rect {
      fill: none;
      stroke: var(--accent-color, #ff9800);
      stroke-width: 0.1;
      stroke-dasharray: 0.2 0.15;
      pointer-events: none;
    }
    .measure {
      stroke: var(--warning-color, #ff9800);
      stroke-width: 0.08;
    }
    .measure-end {
      fill: var(--warning-color, #ff9800);
    }
    .measure-label {
      fill: var(--warning-color, #ff9800);
      text-anchor: middle;
      paint-order: stroke;
      stroke: var(--card-background-color, #fff);
      stroke-width: 0.08;
    }
    .zone {
      fill: var(--secondary-text-color, #888);
      fill-opacity: 0.06;
      stroke: var(--secondary-text-color, #888);
      stroke-width: 0.05;
      stroke-dasharray: 0.25 0.15;
    }
    .editing .room-fill rect,
    .editing .zone {
      cursor: move;
    }
    .sel {
      stroke: var(--accent-color, #ff9800);
      stroke-width: 0.12;
      fill-opacity: 0.25;
    }
    .label {
      fill: var(--primary-text-color, #222);
      text-anchor: middle;
      dominant-baseline: central;
      pointer-events: none;
    }
    .zone-label {
      fill: var(--secondary-text-color, #888);
    }
    .vertex,
    .handle {
      fill: var(--card-background-color, #fff);
      stroke: var(--accent-color, #ff9800);
      stroke-width: 0.06;
      cursor: grab;
    }
    .vertex.first {
      fill: var(--accent-color, #ff9800);
    }
    .preview {
      fill: var(--accent-color, #ff9800);
      fill-opacity: 0.2;
      stroke: var(--accent-color, #ff9800);
      stroke-width: 0.06;
      stroke-dasharray: 0.2 0.1;
      pointer-events: none;
    }
    .toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      margin: 6px 0;
    }
    .tools {
      gap: 4px;
    }
    label {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 0.9em;
    }
    label.wide {
      display: flex;
      margin-bottom: 4px;
    }
    label.wide input {
      flex: 1;
    }
    label.num input {
      width: 4.5em;
    }
    select,
    input {
      font: inherit;
      padding: 4px;
      border-radius: 4px;
      border: 1px solid var(--divider-color, #ccc);
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color, #222);
    }
    button {
      font: inherit;
      padding: 6px 12px;
      border-radius: 6px;
      border: 1px solid var(--divider-color, #ccc);
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color, #222);
      cursor: pointer;
    }
    button.small {
      padding: 3px 8px;
      font-size: 0.85em;
    }
    button.tool.on,
    button.primary {
      background: var(--primary-color, #03a9f4);
      border-color: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }
    button.on {
      border-color: var(--primary-color, #03a9f4);
      color: var(--primary-color, #03a9f4);
    }
    .spacer {
      flex: 1;
    }
    .rev {
      font-size: 0.85em;
      color: var(--secondary-text-color, #666);
    }
    ul.history {
      list-style: none;
      margin: 4px 0 8px;
      padding: 0;
      max-height: 240px;
      overflow-y: auto;
      border: 1px solid var(--divider-color, #ccc);
      border-radius: 6px;
    }
    ul.history li {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      padding: 6px 8px;
      border-bottom: 1px solid var(--divider-color, #eee);
      font-size: 0.9em;
    }
    ul.history li:last-child {
      border-bottom: none;
    }
    ul.history .v {
      font-weight: 500;
      min-width: 5.5em;
    }
    ul.history .when,
    ul.history .what {
      color: var(--secondary-text-color, #666);
    }
    ul.history button {
      margin-left: auto;
    }
    .tag {
      font-size: 0.8em;
      padding: 1px 6px;
      border-radius: 8px;
      background: var(--secondary-background-color, #eee);
    }
    .tag.danger {
      color: var(--error-color, #db4437);
    }
    button.danger {
      color: var(--error-color, #db4437);
    }
    button:disabled {
      opacity: 0.4;
      cursor: default;
    }
    .hint {
      font-size: 0.85em;
      color: var(--secondary-text-color, #666);
      margin: 4px 0;
    }
    .panel {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      margin: 8px 0;
      font-size: 0.9em;
    }
    details.panel {
      display: block;
    }
    .msg {
      padding: 8px 0;
      color: var(--secondary-text-color, #666);
    }
    .msg.error {
      color: var(--error-color, #db4437);
    }
    .msg.ok {
      color: var(--success-color, #4caf50);
    }
    .dirty {
      color: var(--warning-color, #ff9800);
      font-size: 0.85em;
    }
    label.filebtn {
      display: inline-block;
      padding: 6px 12px;
      border-radius: 6px;
      border: 1px solid var(--primary-color, #03a9f4);
      color: var(--primary-color, #03a9f4);
      cursor: pointer;
    }
    label.filebtn input {
      display: none;
    }
    label.filebtn.busy {
      opacity: 0.6;
    }
    a {
      color: var(--primary-color, #03a9f4);
    }
    table.import {
      border-collapse: collapse;
      margin: 6px 0;
    }
    table.import th,
    table.import td {
      text-align: left;
      padding: 3px 10px 3px 0;
      font-size: 0.9em;
    }
    input.gap {
      width: 4.5em;
    }
    input.len {
      width: 6em;
    }
    .actions {
      justify-content: flex-end;
    }
  `;
}

if (!customElements.get(CARD)) {
  customElements.define(CARD, HomePresenceFloorCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: CARD,
    name: "HomePresence floor plan",
    description: "Floor plan with areas – who is where.",
  });
}

// ------------------------------------------------------------------------------------------------ persons & devices
// Second tab of the sidebar page: the same settings as the options flow (household, visitors, sources per person).
const CONFIG_VIEW = "homepresence-config-view";
const SOURCE_FIELDS = [
  ["trackers", "Trackers", "entity", "candidates.trackers"],
  ["rooms", "Room sensors (Bermuda)", "entity", "candidates.rooms"],
  ["faces", "Faces (Frigate)", "text"],
  ["lock_users", "Lock users", "text"],
  ["plates", "Licence plates", "text"],
];

class HomePresenceConfigView extends LitElement {
  static properties = {
    hass: { attribute: false },
    _data: { state: true },
    _roles: { state: true },
    _edit: { state: true },
    _live: { state: true },
    _msg: { state: true },
    _busy: { state: true },
    _texts: { state: true },
    _saving: { state: true },
  };

  constructor() {
    super();
    this._data = null;
    this._roles = null;
    this._edit = {};
    this._texts = {}; // typed but not yet added text values: "<person>|<field>" → text
    this._saving = null;
    this._beforeUnload = (e) => {
      if (this.hasUnsaved) {
        e.preventDefault();
        e.returnValue = "";
      }
    };
    this._live = null;
    this._msg = null;
    this._busy = false;
    this._sub = null;
  }

  connectedCallback() {
    super.connectedCallback();
    window.addEventListener("beforeunload", this._beforeUnload);
    if (this.hass) this._start();
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    window.removeEventListener("beforeunload", this._beforeUnload);
    if (this._sub) this._sub.then((u) => u && u()).catch(() => {});
    this._sub = null;
  }

  updated(changed) {
    if (changed.has("hass") && this.hass && !this._data && !this._busy) this._start();
  }

  _start() {
    if (!this._sub && this.hass.connection) {
      this._sub = this.hass.connection
        .subscribeMessage((m) => (this._live = m), { type: `${WS}/subscribe_live` })
        .catch(() => null);
    }
    this._load();
  }

  async _load() {
    this._busy = true;
    try {
      const data = await this.hass.callWS({ type: "homepresence/config/get" });
      this._data = data;
      const roles = {};
      for (const p of data.candidates.persons) roles[p.entity_id] = "";
      for (const e of data.household) roles[e] = "household";
      for (const e of data.visitors) roles[e] = "visitor";
      this._roles = roles;
      const edit = {};
      for (const p of data.persons) edit[p.entity_id] = JSON.parse(JSON.stringify(p.extra));
      this._edit = edit;
      this._texts = {};
    } catch (err) {
      this._msg = { error: true, text: (err && err.message) || String(err) };
    } finally {
      this._busy = false;
    }
  }

  /** Unsaved changes anywhere on the tab (the panel asks before switching away). */
  get hasUnsaved() {
    if (!this._data || this._saving) return false; // saved: the reload is on its way
    return this._rolesChanged() || this._data.persons.some((p) => this._personChanged(p));
  }

  _toast(message) {
    this.dispatchEvent(new CustomEvent("hass-notification", { detail: { message }, bubbles: true, composed: true }));
  }

  _reloadSoon(text) {
    this._msg = null;
    this._toast(text);
    // saving reloads the integration: read the new state once it is back
    window.setTimeout(() => {
      this._saving = null;
      this._load();
    }, 1500);
  }

  _failed(err) {
    this._saving = null;
    this._msg = { error: true, text: (err && err.message) || String(err) };
  }

  async _saveRoles() {
    const roles = this._roles;
    const household = Object.keys(roles).filter((e) => roles[e] === "household").sort();
    const visitors = Object.keys(roles).filter((e) => roles[e] === "visitor").sort();
    if (!household.length) {
      this._msg = { error: true, text: "Choose at least one person who lives here." };
      return;
    }
    this._saving = "roles";
    try {
      await this.hass.callWS({ type: "homepresence/config/save_persons", household, visitors });
      this._reloadSoon("Saved – HomePresence restarts with the new persons.");
    } catch (err) {
      this._failed(err);
    }
  }

  /** The values to save: the chosen ones plus text typed but not yet added with Enter. */
  _values(eid) {
    const out = { ...this._edit[eid] };
    for (const [field, , kind] of SOURCE_FIELDS) {
      const typed = (this._texts[`${eid}|${field}`] || "").trim();
      if (kind === "text" && typed && !(out[field] || []).includes(typed)) out[field] = [...(out[field] || []), typed];
    }
    return out;
  }

  async _savePerson(eid) {
    this._saving = eid;
    try {
      await this.hass.callWS({ type: "homepresence/config/save_person", entity_id: eid, ...this._values(eid) });
      this._reloadSoon(`Saved – sources of ${this._data.persons.find((p) => p.entity_id === eid).name} updated.`);
    } catch (err) {
      this._failed(err);
    }
  }

  _discardRoles() {
    const roles = {};
    for (const p of this._data.candidates.persons) roles[p.entity_id] = "";
    for (const e of this._data.household) roles[e] = "household";
    for (const e of this._data.visitors) roles[e] = "visitor";
    this._roles = roles;
  }

  _discardPerson(p) {
    this._edit = { ...this._edit, [p.entity_id]: JSON.parse(JSON.stringify(p.extra)) };
    const texts = { ...this._texts };
    for (const [field] of SOURCE_FIELDS) delete texts[`${p.entity_id}|${field}`];
    this._texts = texts;
  }

  _set(eid, field, list) {
    this._edit = { ...this._edit, [eid]: { ...this._edit[eid], [field]: list } };
  }

  _rolesChanged() {
    const d = this._data;
    const r = this._roles;
    const now = (role) => Object.keys(r).filter((e) => r[e] === role).sort().join();
    return now("household") !== [...d.household].sort().join() || now("visitor") !== [...d.visitors].sort().join();
  }

  _personChanged(p) {
    return JSON.stringify(this._values(p.entity_id)) !== JSON.stringify(p.extra);
  }

  render() {
    if (!this._data) {
      return html`<ha-card>
        ${this._msg?.error
          ? html`<div class="msg error" role="alert">${this._msg.text}</div>
              <button class="retry" @click=${() => { this._msg = null; this._load(); }}>Retry</button>`
          : html`<div class="msg" aria-busy="true">Loading …</div>`}
      </ha-card>`;
    }
    const d = this._data;
    const name = (eid) => (this.hass.states[eid] && this.hass.states[eid].attributes.friendly_name) || eid;
    return html`
      ${this._msg
        ? html`<div class="msg ${this._msg.error ? "error" : "ok"}" role=${this._msg.error ? "alert" : "status"}>
            <span>${this._msg.text}</span>
            <button class="x" aria-label="Dismiss" @click=${() => (this._msg = null)}>×</button>
          </div>`
        : nothing}
      <ha-card>
        <h3>Who lives here</h3>
        <div class="hint">Household members count for the house; regular visitors (grandparents, nanny) count as named guests.</div>
        <table class="roles">
          ${d.candidates.persons.map(
            (p) => html`<tr>
              <td>${p.name}</td>
              <td>
                <select data-person=${p.entity_id} @change=${(e) => (this._roles = { ...this._roles, [p.entity_id]: e.target.value })}>
                  <option value="" ?selected=${!this._roles[p.entity_id]}>–</option>
                  <option value="household" ?selected=${this._roles[p.entity_id] === "household"}>Household</option>
                  <option value="visitor" ?selected=${this._roles[p.entity_id] === "visitor"}>Visitor</option>
                </select>
              </td>
            </tr>`,
          )}
        </table>
        <div class="toolbar actions">
          ${this._rolesChanged() ? html`<span class="unsaved">Unsaved changes</span>` : nothing}
          <button class="discard-roles" ?hidden=${!this._rolesChanged()} @click=${this._discardRoles}>Discard</button>
          <button class="primary save-roles" ?disabled=${!this._rolesChanged() || !!this._saving} @click=${this._saveRoles}>
            ${this._saving === "roles" ? "Saving …" : "Save"}
          </button>
        </div>
      </ha-card>
      ${d.persons.map((p) => this._renderPerson(p, name))}
    `;
  }

  _renderPerson(p, name) {
    const edit = this._edit[p.entity_id] || {};
    const live = this._live && this._live.loaded ? this._live : null;
    const devices = live ? live.devices.filter((x) => `person.${x.person}` === p.entity_id) : [];
    return html`<ha-card class="person" data-person=${p.entity_id}>
      <h3>${p.name} <span class="tag">${p.household ? "Household" : "Visitor"}</span></h3>
      <div class="sub">Devices</div>
      ${devices.length
        ? html`<ul class="plain">
            ${devices.map(
              (x) => html`<li>${x.name}${x.model ? html` <span class="muted">(${x.model})</span>` : nothing}:
                ${x.state === "home" ? (x.area ? `home – ${x.area}` : "home") : x.zone || x.state}</li>`,
            )}
          </ul>`
        : html`<div class="hint">No devices found – add a tracker below.</div>`}
      ${SOURCE_FIELDS.map(([field, label, kind]) => {
        const chosen = edit[field] || [];
        const auto = (p.effective[field] || []).filter((v) => !chosen.includes(v));
        const options =
          kind === "entity" ? (field === "trackers" ? this._data.candidates.trackers : this._data.candidates.rooms).filter((e) => !chosen.includes(e)) : [];
        return html`<div class="field">
          <div class="sub">${label}</div>
          <div class="chips">
            ${chosen.map(
              (v) => html`<span class="chip on">${kind === "entity" ? name(v) : v}
                <button class="x" title="Remove" aria-label=${`Remove ${kind === "entity" ? name(v) : v}`} @click=${() => this._set(p.entity_id, field, chosen.filter((c) => c !== v))}>×</button></span>`,
            )}
            ${auto.map((v) => html`<span class="chip auto" title="found automatically">${kind === "entity" ? name(v) : v} · auto</span>`)}
          </div>
          ${kind === "entity"
            ? html`<select class="add" data-field=${field} aria-label=${`Add ${label}`} @change=${(e) => {
                if (e.target.value) this._set(p.entity_id, field, [...chosen, e.target.value].sort());
                e.target.value = "";
              }}>
                <option value="">Add …</option>
                ${options.map((o) => html`<option value=${o}>${name(o)} (${o})</option>`)}
              </select>`
            : html`<input class="add" data-field=${field} placeholder="Add and press Enter" aria-label=${`Add ${label}`}
                .value=${this._texts[`${p.entity_id}|${field}`] || ""}
                @input=${(e) => (this._texts = { ...this._texts, [`${p.entity_id}|${field}`]: e.target.value })}
                @keydown=${(e) => {
                  const v = e.target.value.trim();
                  if (e.key !== "Enter") return;
                  e.preventDefault();
                  if (v && !chosen.includes(v)) this._set(p.entity_id, field, [...chosen, v]);
                  this._texts = { ...this._texts, [`${p.entity_id}|${field}`]: "" };
                }} />`}
        </div>`;
      })}
      ${p.effective.linked && p.effective.linked.length
        ? html`<div class="hint">Same phone (not a second witness): ${p.effective.linked.map(name).join(", ")}</div>`
        : nothing}
      <div class="toolbar actions">
        ${this._personChanged(p) ? html`<span class="unsaved">Unsaved changes</span>` : nothing}
        <button class="discard-person" ?hidden=${!this._personChanged(p)} @click=${() => this._discardPerson(p)}>Discard</button>
        <button class="primary save-person" ?disabled=${!this._personChanged(p) || !!this._saving}
          @click=${() => this._savePerson(p.entity_id)}>${this._saving === p.entity_id ? "Saving …" : "Save"}</button>
      </div>
    </ha-card>`;
  }

  static styles = css`
    :host {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    ha-card {
      display: block;
      padding: 12px 16px;
    }
    h3 {
      margin: 0 0 6px;
      font-weight: 500;
    }
    .sub {
      font-weight: 500;
      margin: 10px 0 4px;
      font-size: 0.9em;
    }
    .hint,
    .muted {
      font-size: 0.85em;
      color: var(--secondary-text-color, #666);
    }
    .msg {
      padding: 6px 0;
    }
    :host > .msg {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 12px;
      border-radius: 8px;
      background: var(--card-background-color, #fff);
      border-left: 4px solid currentColor;
    }
    :host > .msg span {
      flex: 1;
    }
    .msg.error {
      color: var(--error-color, #db4437);
    }
    .msg.ok {
      color: var(--success-color, #4caf50);
    }
    .unsaved {
      margin-right: auto;
      align-self: center;
      font-size: 0.85em;
      color: var(--warning-color, #ff9800);
    }
    [hidden] {
      display: none !important;
    }
    button:focus-visible,
    select:focus-visible,
    input:focus-visible {
      outline: 2px solid var(--primary-color, #03a9f4);
      outline-offset: 1px;
    }
    table.roles td {
      padding: 3px 12px 3px 0;
    }
    .chips {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-bottom: 4px;
    }
    .chip {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 2px 8px;
      border-radius: 12px;
      font-size: 0.85em;
      border: 1px solid var(--divider-color, #ccc);
    }
    .chip.on {
      border-color: var(--primary-color, #03a9f4);
    }
    .chip.auto {
      color: var(--secondary-text-color, #666);
      border-style: dashed;
    }
    .chip .x {
      border: none;
      background: none;
      padding: 0 2px;
      cursor: pointer;
      color: inherit;
      font: inherit;
    }
    .tag {
      font-size: 0.7em;
      padding: 1px 6px;
      border-radius: 8px;
      background: var(--secondary-background-color, #eee);
      vertical-align: middle;
    }
    ul.plain {
      margin: 0;
      padding-left: 18px;
      font-size: 0.9em;
    }
    select,
    input {
      font: inherit;
      padding: 4px;
      border-radius: 4px;
      border: 1px solid var(--divider-color, #ccc);
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color, #222);
    }
    input.add,
    select.add {
      width: min(320px, 100%);
      min-height: 36px;
      box-sizing: border-box;
    }
    .toolbar {
      display: flex;
      justify-content: flex-end;
      gap: 8px;
      margin-top: 10px;
    }
    button {
      font: inherit;
      min-height: 36px;
      padding: 6px 14px;
      border-radius: 6px;
      border: 1px solid var(--divider-color, #ccc);
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color, #222);
      cursor: pointer;
    }
    button.primary {
      background: var(--primary-color, #03a9f4);
      border-color: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }
    button:disabled {
      opacity: 0.4;
      cursor: default;
    }
  `;
}

if (!customElements.get(CONFIG_VIEW)) customElements.define(CONFIG_VIEW, HomePresenceConfigView);

// ------------------------------------------------------------------------------------------------ sidebar panel
// "Floor plan" in the sidebar (registered by the integration): the card on a page of its own, no dashboard needed.
const PANEL = "homepresence-floor-panel";

class HomePresenceFloorPanel extends LitElement {
  static properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    panel: { attribute: false },
    _tab: { state: true },
  };

  constructor() {
    super();
    this.narrow = false;
    this._tab = (window.location.hash || "").replace("#", "") === "persons" ? "persons" : "plan";
  }

  _setTab(tab, focus = false) {
    if (tab === this._tab) return;
    const view = this.renderRoot.querySelector(CONFIG_VIEW);
    if (view && view.hasUnsaved && !window.confirm("Discard unsaved changes?")) return;
    this._tab = tab;
    window.history.replaceState(null, "", tab === "plan" ? window.location.pathname : "#persons");
    if (focus) this.updateComplete.then(() => this.renderRoot.querySelector(`[role="tab"][data-tab="${tab}"]`)?.focus());
  }

  _tabKey(ev) {
    // WAI-ARIA tabs: arrows, Home and End move between the tabs
    const tabs = ["plan", "persons"];
    const i = tabs.indexOf(this._tab);
    const next = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[ev.key];
    if (next === undefined) return;
    ev.preventDefault();
    this._setTab(tabs[(next + tabs.length) % tabs.length], true);
  }

  render() {
    const title = (this.panel && this.panel.title) || "HomePresence";
    return html`
      <header>
        <div class="toolbar">
          <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
          <div class="main-title">${title}</div>
        </div>
        <div class="tabs" role="tablist" aria-label=${title} @keydown=${this._tabKey}>
          <button role="tab" id="tab-plan" class="tab ${this._tab === "plan" ? "on" : ""}" aria-selected=${this._tab === "plan"}
            aria-controls="tabpanel" tabindex=${this._tab === "plan" ? 0 : -1} data-tab="plan"
            @click=${() => this._setTab("plan")}><ha-icon icon="mdi:floor-plan"></ha-icon>Floor plan</button>
          <button role="tab" id="tab-persons" class="tab ${this._tab === "persons" ? "on" : ""}" aria-selected=${this._tab === "persons"}
            aria-controls="tabpanel" tabindex=${this._tab === "persons" ? 0 : -1} data-tab="persons"
            @click=${() => this._setTab("persons")}><ha-icon icon="mdi:account-cog-outline"></ha-icon>Persons & devices</button>
        </div>
      </header>
      <div class="content ${this.narrow ? "narrow" : ""}" id="tabpanel" role="tabpanel" aria-labelledby=${`tab-${this._tab}`}>
        ${this._tab === "persons"
          ? html`<homepresence-config-view .hass=${this.hass}></homepresence-config-view>`
          : html`<homepresence-floor-card .hass=${this.hass} ._config=${{}} class="panel"></homepresence-floor-card>`}
      </div>
    `;
  }

  static styles = css`
    :host {
      display: block;
      min-height: 100vh;
      background: var(--primary-background-color);
    }
    header {
      position: sticky;
      top: 0;
      z-index: 4;
    }
    .toolbar {
      display: flex;
      align-items: center;
      height: var(--header-height, 56px);
      padding: 0 12px;
      box-sizing: border-box;
      background: var(--app-header-background-color, var(--primary-color, #03a9f4));
      color: var(--app-header-text-color, var(--text-primary-color, #fff));
      border-bottom: var(--app-header-border-bottom, none);
    }
    .main-title {
      margin-left: 12px;
      font-size: 20px;
      line-height: 20px;
      flex: 1;
    }
    .tabs {
      display: flex;
      gap: 4px;
      padding: 0 12px;
      background: var(--app-header-background-color, var(--primary-color, #03a9f4));
    }
    .tabs {
      overflow-x: auto;
      scrollbar-width: none;
    }
    .tab {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      white-space: nowrap;
      min-height: 44px;
      --mdc-icon-size: 18px;
      font: inherit;
      padding: 10px 16px;
      border: none;
      border-bottom: 3px solid transparent;
      background: none;
      color: var(--app-header-text-color, var(--text-primary-color, #fff));
      opacity: 0.75;
      cursor: pointer;
    }
    .tab.on {
      opacity: 1;
      border-bottom-color: currentColor;
    }
    .tab:focus-visible {
      outline: 2px solid currentColor;
      outline-offset: -4px;
    }
    .content {
      padding: 16px;
      max-width: 1600px;
      margin: 0 auto;
    }
    .content.narrow {
      padding: 8px;
    }
  `;
}

if (!customElements.get(PANEL)) customElements.define(PANEL, HomePresenceFloorPanel);
