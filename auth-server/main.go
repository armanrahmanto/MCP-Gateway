package main

import (
 "fmt"
 "os"
)

func main() {
 if _,err := loadConfig(os.Getenv); err != nil {
  fmt.Fprintln(os.Stderr,err)
  os.Exit(1)
 }
 // A0 is deliberately non-serving until authorization is implemented.
 fmt.Fprintln(os.Stderr,"authorization server not implemented")
 os.Exit(1)
}
