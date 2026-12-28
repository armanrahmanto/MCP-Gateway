package main

import (
 "crypto/sha256"
 "crypto/subtle"
 "encoding/hex"
 "encoding/json"
 "errors"
 "time"
)

type Consent struct {
 Subject string
 ClientID string
 RedirectURI string
 Scope string
 Challenge string
 State string
 Expires int64
 CSRFHash [32]byte
}

func consentKey(session string) []byte {
 h:=sha256.Sum256([]byte(session))
 return []byte("consent/"+hex.EncodeToString(h[:]))
}

// Called only after verified operator authentication by the future HTTP layer.
func createConsent(s *Store, c Client, subject,redirect,scope,challenge,state string,now time.Time) (string,string,error) {
 if subject=="" || !c.allowsRedirect(redirect) || !c.allowsScope(scope) || len(challenge)!=43 || len(state)>2048 {
  return "","",errors.New("invalid consent request")
 }
 for _,ch:=range challenge {
  if !(ch>='A' && ch<='Z' || ch>='a' && ch<='z' || ch>='0' && ch<='9' || ch=='-' || ch=='_') { return "","",errors.New("invalid challenge") }
 }
 session,err:=randomCredential()
 if err!=nil { return "","",err }
 csrf,err:=randomCredential()
 if err!=nil { return "","",err }
 record:=Consent{subject,c.ID,redirect,scope,challenge,state,now.Add(5*time.Minute).Unix(),sha256.Sum256([]byte(csrf))}
 raw,err:=json.Marshal(record)
 if err!=nil { return "","",err }
 if err=s.Create(consentKey(session),raw);err!=nil { return "","",err }
 return session,csrf,nil
}

func resolveConsent(s *Store,session,csrf,subject string,approve bool,now time.Time) (Consent,error) {
 key:=consentKey(session)
 raw,err:=s.Get(key)
 if err!=nil { return Consent{},err }
 var c Consent
 if err=json.Unmarshal(raw,&c);err!=nil { return Consent{},err }
 digest:=sha256.Sum256([]byte(csrf))
 if subject=="" || c.Subject!=subject || subtle.ConstantTimeCompare(c.CSRFHash[:],digest[:])!=1 || now.Unix()>=c.Expires {
  return Consent{},errors.New("invalid consent session")
 }
 if _,err=s.Consume(key);err!=nil { return Consent{},err }
 if !approve { return Consent{},errors.New("consent denied") }
 return c,nil
}
