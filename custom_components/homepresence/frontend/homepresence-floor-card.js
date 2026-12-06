/* HomePresence floor plan card – one ES module, no build step. Served by the integration itself.
 * Lit is bundled between the markers below (tools/vendor_lit.sh); everything after them is the card. */
// --- lit 3.3.3 (Copyright Google LLC, BSD-3-Clause) – vendored by tools/vendor_lit.sh, do not edit ---
var __hpLit=(()=>{var L=Object.defineProperty;var mt=Object.getOwnPropertyDescriptor;var At=Object.getOwnPropertyNames;var gt=Object.prototype.hasOwnProperty;var yt=(r,t)=>{for(var e in t)L(r,e,{get:t[e],enumerable:!0})},vt=(r,t,e,s)=>{if(t&&typeof t=="object"||typeof t=="function")for(let i of At(t))!gt.call(r,i)&&i!==e&&L(r,i,{get:()=>t[i],enumerable:!(s=mt(t,i))||s.enumerable});return r};var St=r=>vt(L({},"__esModule",{value:!0}),r);var Lt={};yt(Lt,{LitElement:()=>m,css:()=>D,html:()=>ut,nothing:()=>l,svg:()=>$t});var M=globalThis,N=M.ShadowRoot&&(M.ShadyCSS===void 0||M.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,k=Symbol(),Q=new WeakMap,b=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==k)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(N&&t===void 0){let s=e!==void 0&&e.length===1;s&&(t=Q.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&Q.set(e,t))}return t}toString(){return this.cssText}},X=r=>new b(typeof r=="string"?r:r+"",void 0,k),D=(r,...t)=>{let e=r.length===1?r[0]:t.reduce((s,i,o)=>s+(n=>{if(n._$cssResult$===!0)return n.cssText;if(typeof n=="number")return n;throw Error("Value passed to 'css' function must be a 'css' function result: "+n+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+r[o+1],r[0]);return new b(e,r,k)},Y=(r,t)=>{if(N)r.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let s=document.createElement("style"),i=M.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=e.cssText,r.appendChild(s)}},j=N?r=>r:r=>r instanceof CSSStyleSheet?(t=>{let e="";for(let s of t.cssRules)e+=s.cssText;return X(e)})(r):r;var{is:Et,defineProperty:bt,getOwnPropertyDescriptor:Ct,getOwnPropertyNames:wt,getOwnPropertySymbols:xt,getPrototypeOf:Pt}=Object,T=globalThis,tt=T.trustedTypes,Ut=tt?tt.emptyScript:"",Ot=T.reactiveElementPolyfillSupport,C=(r,t)=>r,B={toAttribute(r,t){switch(t){case Boolean:r=r?Ut:null;break;case Object:case Array:r=r==null?r:JSON.stringify(r)}return r},fromAttribute(r,t){let e=r;switch(t){case Boolean:e=r!==null;break;case Number:e=r===null?null:Number(r);break;case Object:case Array:try{e=JSON.parse(r)}catch{e=null}}return e}},st=(r,t)=>!Et(r,t),et={attribute:!0,type:String,converter:B,reflect:!1,useDefault:!1,hasChanged:st};Symbol.metadata??=Symbol("metadata"),T.litPropertyMetadata??=new WeakMap;var $=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=et){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);i!==void 0&&bt(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:o}=Ct(this.prototype,t)??{get(){return this[e]},set(n){this[e]=n}};return{get:i,set(n){let c=i?.call(this);o?.call(this,n),this.requestUpdate(t,c,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??et}static _$Ei(){if(this.hasOwnProperty(C("elementProperties")))return;let t=Pt(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(C("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(C("properties"))){let e=this.properties,s=[...wt(e),...xt(e)];for(let i of s)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[s,i]of e)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[e,s]of this.elementProperties){let i=this._$Eu(e,s);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let s=new Set(t.flat(1/0).reverse());for(let i of s)e.unshift(j(i))}else t!==void 0&&e.push(j(t));return e}static _$Eu(t,e){let s=e.attribute;return s===!1?void 0:typeof s=="string"?s:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return Y(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(i!==void 0&&s.reflect===!0){let o=(s.converter?.toAttribute!==void 0?s.converter:B).toAttribute(e,s.type);this._$Em=t,o==null?this.removeAttribute(i):this.setAttribute(i,o),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let o=s.getPropertyOptions(i),n=typeof o.converter=="function"?{fromAttribute:o.converter}:o.converter?.fromAttribute!==void 0?o.converter:B;this._$Em=i;let c=n.fromAttribute(e,o.type);this[i]=c??this._$Ej?.get(i)??c,this._$Em=null}}requestUpdate(t,e,s,i=!1,o){if(t!==void 0){let n=this.constructor;if(i===!1&&(o=this[t]),s??=n.getPropertyOptions(t),!((s.hasChanged??st)(o,e)||s.useDefault&&s.reflect&&o===this._$Ej?.get(t)&&!this.hasAttribute(n._$Eu(t,s))))return;this.C(t,e,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:o},n){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,n??e??this[t]),o!==!0||n!==void 0)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,o]of this._$Ep)this[i]=o;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,o]of s){let{wrapped:n}=o,c=this[i];n!==!0||this._$AL.has(i)||c===void 0||this.C(i,void 0,o,c)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(e)):this._$EM()}catch(s){throw t=!1,this._$EM(),s}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};$.elementStyles=[],$.shadowRootOptions={mode:"open"},$[C("elementProperties")]=new Map,$[C("finalized")]=new Map,Ot?.({ReactiveElement:$}),(T.reactiveElementVersions??=[]).push("2.1.2");var F=globalThis,it=r=>r,R=F.trustedTypes,rt=R?R.createPolicy("lit-html",{createHTML:r=>r}):void 0,ct="$lit$",f=`lit$${Math.random().toFixed(9).slice(2)}$`,pt="?"+f,Ht=`<${pt}>`,y=document,x=()=>y.createComment(""),P=r=>r===null||typeof r!="object"&&typeof r!="function",J=Array.isArray,Mt=r=>J(r)||typeof r?.[Symbol.iterator]=="function",z=`[ 	
\f\r]`,w=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,ot=/-->/g,nt=/>/g,A=RegExp(`>|${z}(?:([^\\s"'>=/]+)(${z}*=${z}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),ht=/'/g,at=/"/g,dt=/^(?:script|style|textarea|title)$/i,Z=r=>(t,...e)=>({_$litType$:r,strings:t,values:e}),ut=Z(1),$t=Z(2),It=Z(3),v=Symbol.for("lit-noChange"),l=Symbol.for("lit-nothing"),lt=new WeakMap,g=y.createTreeWalker(y,129);function _t(r,t){if(!J(r)||!r.hasOwnProperty("raw"))throw Error("invalid template strings array");return rt!==void 0?rt.createHTML(t):t}var Nt=(r,t)=>{let e=r.length-1,s=[],i,o=t===2?"<svg>":t===3?"<math>":"",n=w;for(let c=0;c<e;c++){let h=r[c],p,d,a=-1,u=0;for(;u<h.length&&(n.lastIndex=u,d=n.exec(h),d!==null);)u=n.lastIndex,n===w?d[1]==="!--"?n=ot:d[1]!==void 0?n=nt:d[2]!==void 0?(dt.test(d[2])&&(i=RegExp("</"+d[2],"g")),n=A):d[3]!==void 0&&(n=A):n===A?d[0]===">"?(n=i??w,a=-1):d[1]===void 0?a=-2:(a=n.lastIndex-d[2].length,p=d[1],n=d[3]===void 0?A:d[3]==='"'?at:ht):n===at||n===ht?n=A:n===ot||n===nt?n=w:(n=A,i=void 0);let _=n===A&&r[c+1].startsWith("/>")?" ":"";o+=n===w?h+Ht:a>=0?(s.push(p),h.slice(0,a)+ct+h.slice(a)+f+_):h+f+(a===-2?c:_)}return[_t(r,o+(r[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),s]},U=class r{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let o=0,n=0,c=t.length-1,h=this.parts,[p,d]=Nt(t,e);if(this.el=r.createElement(p,s),g.currentNode=this.el.content,e===2||e===3){let a=this.el.content.firstChild;a.replaceWith(...a.childNodes)}for(;(i=g.nextNode())!==null&&h.length<c;){if(i.nodeType===1){if(i.hasAttributes())for(let a of i.getAttributeNames())if(a.endsWith(ct)){let u=d[n++],_=i.getAttribute(a).split(f),H=/([.?@])?(.*)/.exec(u);h.push({type:1,index:o,name:H[2],strings:_,ctor:H[1]==="."?V:H[1]==="?"?W:H[1]==="@"?q:E}),i.removeAttribute(a)}else a.startsWith(f)&&(h.push({type:6,index:o}),i.removeAttribute(a));if(dt.test(i.tagName)){let a=i.textContent.split(f),u=a.length-1;if(u>0){i.textContent=R?R.emptyScript:"";for(let _=0;_<u;_++)i.append(a[_],x()),g.nextNode(),h.push({type:2,index:++o});i.append(a[u],x())}}}else if(i.nodeType===8)if(i.data===pt)h.push({type:2,index:o});else{let a=-1;for(;(a=i.data.indexOf(f,a+1))!==-1;)h.push({type:7,index:o}),a+=f.length-1}o++}}static createElement(t,e){let s=y.createElement("template");return s.innerHTML=t,s}};function S(r,t,e=r,s){if(t===v)return t;let i=s!==void 0?e._$Co?.[s]:e._$Cl,o=P(t)?void 0:t._$litDirective$;return i?.constructor!==o&&(i?._$AO?.(!1),o===void 0?i=void 0:(i=new o(r),i._$AT(r,e,s)),s!==void 0?(e._$Co??=[])[s]=i:e._$Cl=i),i!==void 0&&(t=S(r,i._$AS(r,t.values),i,s)),t}var I=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??y).importNode(e,!0);g.currentNode=i;let o=g.nextNode(),n=0,c=0,h=s[0];for(;h!==void 0;){if(n===h.index){let p;h.type===2?p=new O(o,o.nextSibling,this,t):h.type===1?p=new h.ctor(o,h.name,h.strings,this,t):h.type===6&&(p=new K(o,this,t)),this._$AV.push(p),h=s[++c]}n!==h?.index&&(o=g.nextNode(),n++)}return g.currentNode=y,i}p(t){let e=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}},O=class r{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=l,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=S(this,t,e),P(t)?t===l||t==null||t===""?(this._$AH!==l&&this._$AR(),this._$AH=l):t!==this._$AH&&t!==v&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):Mt(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==l&&P(this._$AH)?this._$AA.nextSibling.data=t:this.T(y.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i=typeof s=="number"?this._$AC(t):(s.el===void 0&&(s.el=U.createElement(_t(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let o=new I(i,this),n=o.u(this.options);o.p(e),this.T(n),this._$AH=o}}_$AC(t){let e=lt.get(t.strings);return e===void 0&&lt.set(t.strings,e=new U(t)),e}k(t){J(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let o of t)i===e.length?e.push(s=new r(this.O(x()),this.O(x()),this,this.options)):s=e[i],s._$AI(o),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let s=it(t).nextSibling;it(t).remove(),t=s}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},E=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,o){this.type=1,this._$AH=l,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=o,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=l}_$AI(t,e=this,s,i){let o=this.strings,n=!1;if(o===void 0)t=S(this,t,e,0),n=!P(t)||t!==this._$AH&&t!==v,n&&(this._$AH=t);else{let c=t,h,p;for(t=o[0],h=0;h<o.length-1;h++)p=S(this,c[s+h],e,h),p===v&&(p=this._$AH[h]),n||=!P(p)||p!==this._$AH[h],p===l?t=l:t!==l&&(t+=(p??"")+o[h+1]),this._$AH[h]=p}n&&!i&&this.j(t)}j(t){t===l?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},V=class extends E{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===l?void 0:t}},W=class extends E{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==l)}},q=class extends E{constructor(t,e,s,i,o){super(t,e,s,i,o),this.type=5}_$AI(t,e=this){if((t=S(this,t,e,0)??l)===v)return;let s=this._$AH,i=t===l&&s!==l||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,o=t!==l&&(s===l||i);i&&this.element.removeEventListener(this.name,this,s),o&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},K=class{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){S(this,t)}};var Tt=F.litHtmlPolyfillSupport;Tt?.(U,O),(F.litHtmlVersions??=[]).push("3.3.3");var ft=(r,t,e)=>{let s=e?.renderBefore??t,i=s._$litPart$;if(i===void 0){let o=e?.renderBefore??null;s._$litPart$=i=new O(t.insertBefore(x(),o),o,void 0,e??{})}return i._$AI(r),i};var G=globalThis,m=class extends ${constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=ft(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return v}};m._$litElement$=!0,m.finalized=!0,G.litElementHydrateSupport?.({LitElement:m});var Rt=G.litElementPolyfillSupport;Rt?.({LitElement:m});(G.litElementVersions??=[]).push("4.2.2");return St(Lt);})();
// --- end lit ---

const { LitElement, html, css, svg, nothing } = __hpLit;

const NO_FLOOR = "_none";
const WS = "homepresence/map";
const CARD = "homepresence-floor-card";
const MIN_EXTENT = { w: 20, h: 12 };

// ------------------------------------------------------------------------------------------------ texts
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
    saved: "Saved.",
    floor: "Floor",
    no_floor: "Without floor",
    grid: "Grid",
    tool: "Tool",
    t_select: "Select",
    t_outline: "Outer wall",
    t_rect: "Area",
    t_away: "Away zone",
    area: "Area",
    other_areas: "Other floors",
    hint_select: "Tap a rectangle to select it; drag it or its corners. Drag the corners of the wall.",
    hint_outline: "Tap to add corners of the outer wall. Tap the first corner to finish.",
    hint_rect: "Drag a rectangle for the chosen area. An area may have several (L shape).",
    hint_away: "Drag the rectangle where people who are away are shown (outside the house).",
    undo_point: "Remove last corner",
    clear_outline: "Clear wall",
    selected: "Selected",
    outdoor: "Outdoor",
    remove: "Remove",
    background: "Background image",
    bg_url: "Image (/local/…)",
    bg_scale: "m per 100 px",
    bg_opacity: "Opacity",
    away: "Away",
    unsaved: "unsaved",
    drawn: "drawn",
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
    saved: "Gespeichert.",
    floor: "Stockwerk",
    no_floor: "Ohne Stockwerk",
    grid: "Raster",
    tool: "Werkzeug",
    t_select: "Auswahl",
    t_outline: "Aussenwand",
    t_rect: "Bereich",
    t_away: "Away-Zone",
    area: "Bereich",
    other_areas: "Andere Stockwerke",
    hint_select: "Rechteck antippen zum Auswählen; verschieben oder an den Ecken ziehen. Wand-Ecken lassen sich ziehen.",
    hint_outline: "Tippen setzt Ecken der Aussenwand. Erste Ecke antippen schliesst sie.",
    hint_rect: "Rechteck für den gewählten Bereich aufziehen. Ein Bereich darf mehrere haben (L-Form).",
    hint_away: "Rechteck aufziehen, in dem Abwesende erscheinen (ausserhalb des Hauses).",
    undo_point: "Letzte Ecke entfernen",
    clear_outline: "Wand löschen",
    selected: "Ausgewählt",
    outdoor: "Aussen",
    remove: "Entfernen",
    background: "Hintergrundbild",
    bg_url: "Bild (/local/…)",
    bg_scale: "m pro 100 px",
    bg_opacity: "Deckkraft",
    away: "Weg",
    unsaved: "nicht gespeichert",
    drawn: "gezeichnet",
  },
};

// ------------------------------------------------------------------------------------------------ helpers
const r2 = (v) => Math.round(v * 100) / 100;
const clone = (o) => JSON.parse(JSON.stringify(o));
const emptyFloor = () => ({
  outline: [],
  background: { url: null, x: 0, y: 0, scale: 1, opacity: 0.4 },
  areas: [],
  virtual_zones: [],
  pins: {},
});

function rectsOf(floor) {
  const out = [];
  floor.areas.forEach((a, gi) => a.rects.forEach((r, ri) => out.push({ group: "area", gi, ri, r })));
  floor.virtual_zones.forEach((z, gi) => z.rects.forEach((r, ri) => out.push({ group: "zone", gi, ri, r })));
  return out;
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
    w = Math.max(w, bg.x + (bgSize.w * bg.scale) / 100);
    h = Math.max(h, bg.y + (bgSize.h * bg.scale) / 100);
  }
  return { w, h };
}

/** Largest rect of a list – where the label goes. */
const largest = (rects) => rects.reduce((a, b) => (b.w * b.h > a.w * a.h ? b : a), rects[0]);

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
    _error: { state: true },
    _bgSize: { state: true },
    _dirty: { state: true },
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
  }

  static getStubConfig(hass) {
    const floors = Object.keys((hass && hass.floors) || {});
    return { floor: floors[0] || NO_FLOOR };
  }

  setConfig(config) {
    this._config = { ...config };
    if (this._map) this._floorId = this._config.floor || this._floorId;
  }

  getCardSize() {
    return 6;
  }

  _t(key) {
    const lang = ((this.hass && (this.hass.locale?.language || this.hass.language)) || "en").slice(0, 2);
    return (TEXT[lang] || TEXT.en)[key] || TEXT.en[key] || key;
  }

  updated(changed) {
    if (changed.has("hass") && this.hass && !this._map && !this._loading && !this._error) this._load();
  }

  async _load() {
    this._loading = true;
    try {
      const res = await this.hass.callWS({ type: `${WS}/get` });
      this._map = res.map;
      this._meta = { floors: res.floors, areas: res.areas };
      this._floorId = (this._config && this._config.floor) || (res.floors[0] && res.floors[0].floor_id) || NO_FLOOR;
    } catch (err) {
      this._error = (err && err.message) || String(err);
    } finally {
      this._loading = false;
    }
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
    if (this._error) return html`<ha-card><div class="msg error">${this._error}</div></ha-card>`;
    if (!this._map) return html`<ha-card><div class="msg">${this._t("loading")}</div></ha-card>`;
    return html`<ha-card>${this._edit ? this._renderEditor() : this._renderView()}</ha-card>`;
  }

  _renderView() {
    const floor = this._map.floors[this._floorId];
    return html`
      <div class="head">
        <span class="title">${this._config.title || this._floorName(this._floorId)}</span>
        ${this._isAdmin ? html`<button class="small" @click=${this._startEdit}>${this._t("edit")}</button>` : nothing}
      </div>
      ${floor ? this._renderPlan(floor, false) : html`<div class="msg">${this._t("no_plan")}</div>`}
    `;
  }

  _renderPlan(floor, editing) {
    const ext = extentOf(floor, this._bgSize);
    const w = editing ? Math.max(ext.w + 4, MIN_EXTENT.w) : Math.max(ext.w, 1);
    const h = editing ? Math.max(ext.h + 4, MIN_EXTENT.h) : Math.max(ext.h, 1);
    const pad = editing ? 1 : 0.3;
    const g = this._grid;
    const bg = floor.background;
    const sel = this._sel;
    const label = Math.max(0.3, Math.min(0.5, Math.max(w, h) / 40));
    return html`
      <svg
        class="plan ${editing ? "editing" : ""}"
        viewBox="${-pad} ${-pad} ${w + 2 * pad} ${h + 2 * pad}"
        tabindex=${editing ? 0 : -1}
        @pointerdown=${editing ? this._down : null}
        @pointermove=${editing ? this._move : null}
        @pointerup=${editing ? this._up : null}
        @pointercancel=${editing ? this._up : null}
        @keydown=${editing ? this._key : null}
      >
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
        ${bg && bg.url && this._bgSize
          ? svg`<image href=${bg.url} x=${bg.x} y=${bg.y} width=${(this._bgSize.w * bg.scale) / 100}
              height=${(this._bgSize.h * bg.scale) / 100} opacity=${bg.opacity} preserveAspectRatio="none" />`
          : nothing}
        ${floor.outline.length >= 2
          ? svg`<polygon class="outline" points=${floor.outline.map((p) => p.join(",")).join(" ")} />`
          : nothing}
        ${floor.virtual_zones.map((z, gi) =>
          z.rects.map(
            (r, ri) => svg`<rect class="zone ${sel && sel.group === "zone" && sel.gi === gi && sel.ri === ri ? "sel" : ""}"
              x=${r.x} y=${r.y} width=${r.w} height=${r.h} data-kind="rect" data-group="zone" data-gi=${gi} data-ri=${ri} />`,
          ),
        )}
        ${floor.areas.map((a, gi) =>
          a.rects.map(
            (r, ri) => svg`<rect class="area ${a.outdoor ? "outdoor" : ""} ${sel && sel.group === "area" && sel.gi === gi && sel.ri === ri ? "sel" : ""}"
              x=${r.x} y=${r.y} width=${r.w} height=${r.h} data-kind="rect" data-group="area" data-gi=${gi} data-ri=${ri} />`,
          ),
        )}
        ${floor.areas.map((a) => {
          const r = largest(a.rects);
          return svg`<text class="label" x=${r.x + r.w / 2} y=${r.y + r.h / 2} font-size=${label}>${this._areaName(a.area_id)}</text>`;
        })}
        ${floor.virtual_zones.map((z) => {
          const r = largest(z.rects);
          return svg`<text class="label zone-label" x=${r.x + r.w / 2} y=${r.y + r.h / 2} font-size=${label}>${this._t("away")}</text>`;
        })}
        ${editing ? this._renderEditOverlay(floor, label) : nothing}
      </svg>
    `;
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
    if (r && this._tool === "select") {
      for (const [c, x, y] of [
        ["nw", r.x, r.y],
        ["ne", r.x + r.w, r.y],
        ["sw", r.x, r.y + r.h],
        ["se", r.x + r.w, r.y + r.h],
      ]) {
        out.push(svg`<circle class="handle" cx=${x} cy=${y} r=${hr} data-kind="handle" data-corner=${c} />`);
      }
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
        ${this._dirty ? html`<span class="dirty">● ${this._t("unsaved")}</span>` : nothing}
      </div>
      <div class="toolbar tools">
        ${["select", "outline", "rect", "away"].map(
          (t) => html`<button class="tool ${this._tool === t ? "on" : ""}" @click=${() => this._setTool(t)}>
            ${this._t(`t_${t}`)}
          </button>`,
        )}
      </div>
      ${this._tool === "rect"
        ? html`<div class="toolbar">
            <label>${this._t("area")}
              <select @change=${(e) => (this._areaId = e.target.value)}>
                ${here.map(opt)}
                ${others.length ? html`<optgroup label=${this._t("other_areas")}>${others.map(opt)}</optgroup>` : nothing}
              </select>
            </label>
          </div>`
        : nothing}
      ${this._tool === "outline"
        ? html`<div class="toolbar">
            <button class="small" @click=${this._undoPoint} ?disabled=${!d.outline.length}>${this._t("undo_point")}</button>
            <button class="small" @click=${this._clearOutline} ?disabled=${!d.outline.length}>${this._t("clear_outline")}</button>
          </div>`
        : nothing}
      <div class="hint">${this._t(`hint_${this._tool}`)}</div>
      ${this._renderPlan(d, true)}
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
      <details class="panel">
        <summary>${this._t("background")}</summary>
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
      ${this._msg ? html`<div class="msg ${this._msg.error ? "error" : "ok"}">${this._msg.text}</div>` : nothing}
      <div class="toolbar actions">
        <button class="primary" @click=${this._save}>${this._t("save")}</button>
        <button @click=${this._cancel}>${this._t("cancel")}</button>
        ${this._map.floors[this._floorId]
          ? html`<button class="danger" @click=${this._deleteFloor}>${this._t("delete_floor")}</button>`
          : nothing}
      </div>
    `;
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
    this._dirty = false;
    this._msg = null;
    const here = this._meta.areas.find((a) => a.floor_id === fid) || this._meta.areas[0];
    this._areaId = here ? here.area_id : null;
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
    this._tool = t;
    this._sel = null;
    this._preview = null;
  }

  _changed() {
    this._dirty = true;
    this._msg = null;
    this._draft = { ...this._draft };
  }

  _loadBg(url) {
    this._bgSize = null;
    if (!url) return;
    const img = new Image();
    img.onload = () => {
      if (this._draft && this._draft.background.url === url) this._bgSize = { w: img.naturalWidth, h: img.naturalHeight };
      else if (!this._edit) this._bgSize = { w: img.naturalWidth, h: img.naturalHeight };
    };
    img.src = url;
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
    r[key] = key === "w" || key === "h" ? Math.max(this._grid, r2(v)) : r2(v);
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
    const el = this.renderRoot.querySelector("svg.plan");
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
    const t = ev.target;
    const ds = t.dataset || {};
    const p = this._point(ev);
    const d = this._draft;
    const capture = () => ev.currentTarget.setPointerCapture && ev.currentTarget.setPointerCapture(ev.pointerId);
    if (this._tool === "select") {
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
      const q = [this._snap(p.x), this._snap(p.y)];
      const first = d.outline[0];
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
    if (this._tool === "rect" || this._tool === "away") {
      if (this._tool === "rect" && !this._areaId) return;
      this._drag = { mode: "new", p0: { x: this._snap(p.x), y: this._snap(p.y) } };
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
      const x = s(p.x);
      const y = s(p.y);
      this._preview = {
        x: Math.min(drag.p0.x, x),
        y: Math.min(drag.p0.y, y),
        w: r2(Math.abs(x - drag.p0.x)),
        h: r2(Math.abs(y - drag.p0.y)),
      };
      return;
    }
    if (drag.mode === "vertex") {
      this._draft.outline[drag.vi] = [s(p.x), s(p.y)];
      this._changed();
      return;
    }
    const r = this._selRect();
    if (!r) return;
    const o = drag.orig;
    if (drag.mode === "move") {
      r.x = s(o.x + p.x - drag.p0.x);
      r.y = s(o.y + p.y - drag.p0.y);
    } else if (drag.mode === "resize") {
      let x1 = o.x;
      let y1 = o.y;
      let x2 = o.x + o.w;
      let y2 = o.y + o.h;
      if (drag.corner.includes("w")) x1 = Math.min(s(p.x), x2 - g);
      else x2 = Math.max(s(p.x), x1 + g);
      if (drag.corner.includes("n")) y1 = Math.min(s(p.y), y2 - g);
      else y2 = Math.max(s(p.y), y1 + g);
      Object.assign(r, { x: r2(x1), y: r2(y1), w: r2(x2 - x1), h: r2(y2 - y1) });
    }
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
    if ((ev.key === "Delete" || ev.key === "Backspace") && this._sel) {
      this._removeSel();
      ev.preventDefault();
    } else if (ev.key === "Escape") {
      this._sel = null;
      this._preview = null;
      this._drag = null;
    }
  }

  // -------------------------------------------------------------------------------------------- save
  async _save() {
    try {
      const res = await this.hass.callWS({ type: `${WS}/save_floor`, floor_id: this._floorId, floor: this._draft });
      this._map = { ...this._map, floors: { ...this._map.floors, [res.floor_id]: res.floor } };
      this._draft = clone(res.floor);
      this._dirty = false;
      this._msg = { text: this._t("saved") };
    } catch (err) {
      this._msg = { text: (err && err.message) || String(err), error: true };
    }
  }

  _cancel() {
    if (this._dirty && !confirm(this._t("confirm_discard"))) return;
    this._edit = false;
    this._draft = null;
    this._sel = null;
    this._dirty = false;
    this._msg = null;
    const floor = this._map.floors[this._floorId];
    this._loadBg(floor && floor.background && floor.background.url);
  }

  async _deleteFloor() {
    if (!confirm(this._t("confirm_delete"))) return;
    try {
      await this.hass.callWS({ type: `${WS}/delete_floor`, floor_id: this._floorId });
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
    }
    .head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 8px;
    }
    .title {
      font-size: 1.15em;
      font-weight: 500;
    }
    svg.plan {
      width: 100%;
      height: auto;
      max-height: 75vh;
      display: block;
      user-select: none;
      outline: none;
    }
    svg.plan.editing {
      touch-action: none;
      background: var(--secondary-background-color, #f5f5f5);
      border-radius: 6px;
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
    .area {
      fill: var(--primary-color, #03a9f4);
      fill-opacity: 0.12;
      stroke: var(--primary-color, #03a9f4);
      stroke-width: 0.05;
    }
    .area.outdoor {
      fill: var(--success-color, #4caf50);
      stroke: var(--success-color, #4caf50);
    }
    .zone {
      fill: var(--secondary-text-color, #888);
      fill-opacity: 0.06;
      stroke: var(--secondary-text-color, #888);
      stroke-width: 0.05;
      stroke-dasharray: 0.25 0.15;
    }
    .editing .area,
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
