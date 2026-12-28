package main

import (
 "crypto/rand"
 "crypto/subtle"
 "errors"
 "sync"
 "time"

 "golang.org/x/crypto/argon2"
)

const passwordMemory = 19*1024
const passwordTime = 2

func passwordRecord(password string) ([]byte,error) {
 if len(password)<16 || len(password)>1024 { return nil,errors.New("password length must be 16 to 1024 bytes") }
 salt:=make([]byte,16)
 if _,err:=rand.Read(salt);err!=nil { return nil,err }
 return append(salt,argon2.IDKey([]byte(password),salt,passwordTime,passwordMemory,1,32)...),nil
}

type OperatorAuth struct {
 mu sync.Mutex
 record [48]byte
 next time.Time
 failures int
}

func newOperatorAuth(record []byte) (*OperatorAuth,error) {
 if len(record)!=48 { return nil,errors.New("invalid operator credential") }
 a:=&OperatorAuth{}
 copy(a.record[:],record)
 return a,nil
}

func (a *OperatorAuth) verify(password string) bool {
 if !a.mu.TryLock() { return false }
 defer a.mu.Unlock()
 if time.Now().Before(a.next) { return false }
 valid:=false
 if len(password)<=1024 {
  digest:=argon2.IDKey([]byte(password),a.record[:16],passwordTime,passwordMemory,1,32)
  valid=subtle.ConstantTimeCompare(digest,a.record[16:])==1
 }
 if valid { a.failures=0; a.next=time.Time{}; return true }
 if a.failures<6 { a.failures++ }
 a.next=time.Now().Add(time.Second*time.Duration(1<<a.failures))
 return false
}
