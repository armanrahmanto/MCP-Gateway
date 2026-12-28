package main

import (
 "crypto/sha256"
 "encoding/hex"
 "encoding/json"
 "errors"
 "net/http"
 "time"
)

const operatorCookie = "__Host-gateway-operator"
const sessionTTL = 15*time.Minute

type OperatorSession struct {
 Subject string
 Expires int64
}

func operatorKey(token string) []byte {
 h:=sha256.Sum256([]byte(token))
 return []byte("operator-session/"+hex.EncodeToString(h[:]))
}

func issueSession(s *Store,w http.ResponseWriter,now time.Time) error {
 token,err:=randomCredential()
 if err!=nil { return err }
 raw,err:=json.Marshal(OperatorSession{"operator",now.Add(sessionTTL).Unix()})
 if err!=nil { return err }
 if err=s.Create(operatorKey(token),raw);err!=nil { return err }
 http.SetCookie(w,&http.Cookie{Name:operatorCookie,Value:token,Path:"/",Secure:true,HttpOnly:true,SameSite:http.SameSiteStrictMode,MaxAge:int(sessionTTL.Seconds())})
 return nil
}

func authenticatedSubject(s *Store,r *http.Request,now time.Time) (string,error) {
 c,err:=r.Cookie(operatorCookie)
 if err!=nil || len(c.Value)!=43 { return "",errors.New("invalid session") }
 raw,err:=s.Get(operatorKey(c.Value))
 if err!=nil { return "",err }
 var session OperatorSession
 if err=json.Unmarshal(raw,&session);err!=nil { return "",err }
 if session.Subject!="operator" || now.Unix()>=session.Expires { return "",errors.New("expired or invalid session") }
 return session.Subject,nil
}

// Isolated handler; TLS termination and browser flow must be verified before serving.
func loginHandler(s *Store,a *OperatorAuth,issuer string) http.Handler {
 return http.HandlerFunc(func(w http.ResponseWriter,r *http.Request){
  w.Header().Set("Cache-Control","no-store")
  if r.Method!="POST" { w.Header().Set("Allow","POST"); http.Error(w,"method not allowed",405); return }
  if r.Header.Get("Origin")!=issuer { http.Error(w,"forbidden",403); return }
  r.Body=http.MaxBytesReader(w,r.Body,4096)
  if err:=r.ParseForm();err!=nil { http.Error(w,"invalid request",400); return }
  if len(r.PostForm["password"])!=1 || !a.verify(r.PostForm.Get("password")) { http.Error(w,"login failed",401); return }
  if old,err:=r.Cookie(operatorCookie);err==nil {
   if _,err=s.Consume(operatorKey(old.Value));err!=nil && !errors.Is(err,ErrNotFound) { http.Error(w,"unavailable",503); return }
  }
  if err:=issueSession(s,w,time.Now());err!=nil { http.Error(w,"unavailable",503); return }
  w.WriteHeader(204)
 })
}
