import Fto.ShellChecks.K10
import Fto.ShellChecks.K11
namespace Fto.Shell
theorem all : Covered 0 11520 :=
  (combine (combine (combine K00.verified
  (combine K01.verified
  K02.verified))
  (combine K03.verified
  (combine K04.verified
  K05.verified)))
  (combine (combine K06.verified
  (combine K07.verified
  K08.verified))
  (combine K09.verified
  (combine K10.verified
  K11.verified))))
end Fto.Shell
