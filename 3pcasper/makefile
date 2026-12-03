.PHONY: clean
.SECONDARY:
EQYMLS := $(wildcard data/equips/*.yaml)
EQTCLS := $(patsubst data/equips/%.yaml,var/equips/%.tcl,$(EQYMLS))
EQGEOS := $(patsubst data/equips/%.yaml,var/equips/%.g,$(EQYMLS))
#EQTCLS := $(patsubst %.yaml,%.tcl,$(EQYMLS))

site: site.g

site.g: var/equips.g var/skell.g
	cp var/skell.g site.g
	mged -c site.g dbconcat var/equips.g

var/equips.g: $(EQGEOS)
	@for f in $^; do \
		mged -c $@ dbconcat -O $$f; \
	done

var/skell.g: var/skell.tcl
	cat $< |mged -c $@;echo $?

var/skell.tcl: data/skell_spec.yaml
	./cas.py skell $< > $@


var/equips/%.g: var/equips/%.tcl
	cat $< |mged -c $@;echo $?

var/equips/%.tcl: data/equips/%.yaml data/skell_spec.yaml 
	./cas.py pv $* > $@

clean:
	rm -fv var/*.g var/*.tcl var/equips/* *.g

